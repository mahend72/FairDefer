"""LightGBM/Optuna models with disjoint validation selection and calibration."""
import numpy as np
import pandas as pd
import lightgbm as lgb
import optuna
from scipy.special import expit, logit
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

from .data import Encoder

optuna.logging.set_verbosity(optuna.logging.WARNING)


def undo_weighting(q, positive_weight, negative_weight):
    q = np.clip(q, 1e-8, 1 - 1e-8)
    return q * negative_weight / (positive_weight * (1 - q) + negative_weight * q)


class ProbabilityModel:
    def fit(self, X, y, Xv, yv, Xc, yc, seed, trials=20, threads=2, weights=(1.0, 1.0)):
        if not len(y) or not len(yv) or not len(yc):
            raise ValueError("Empty training, selection, or calibration stratum")
        self.weights = weights
        self.constant = None
        self.calibrator = None
        if len(np.unique(y)) < 2:
            # Explicit smoothed fallback; never synthesize missing error examples.
            self.constant = float((np.sum(y) + 0.5) / (len(y) + 1))
            self.metadata = {"fallback": "single_class_Jeffreys", "n": len(y), "probability": self.constant}
            return self
        wp, wn = weights
        train_weights = np.where(y == 1, wp, wn)
        val_weights = np.where(yv == 1, wp, wn)
        fixed = dict(objective="binary", verbosity=-1, random_state=seed, n_jobs=threads,
                     deterministic=True, force_col_wise=True)

        def objective(trial):
            params = {"n_estimators": trial.suggest_int("n_estimators", 60, 200, step=20),
                      "num_leaves": trial.suggest_categorical("num_leaves", [7, 15, 31]),
                      "learning_rate": trial.suggest_float("learning_rate", 0.025, 0.15, log=True),
                      "min_child_samples": trial.suggest_int("min_child_samples", 20, 100, step=20),
                      "reg_lambda": trial.suggest_float("reg_lambda", 0.01, 10, log=True)}
            model = lgb.LGBMClassifier(**fixed, **params)
            model.fit(X, y, sample_weight=train_weights)
            return log_loss(yv, model.predict_proba(Xv)[:, 1], sample_weight=val_weights, labels=[0, 1])

        study = optuna.create_study(direction="minimize", sampler=optuna.samplers.TPESampler(seed=seed))
        study.optimize(objective, n_trials=trials)
        self.model = lgb.LGBMClassifier(**fixed, **study.best_params)
        self.model.fit(X, y, sample_weight=train_weights)
        raw_c = self.raw(Xc)
        if len(np.unique(yc)) == 2:
            self.calibrator = LogisticRegression(C=1000, random_state=seed, solver="lbfgs")
            self.calibrator.fit(logit(np.clip(raw_c, 1e-8, 1-1e-8))[:, None], yc)
        self.metadata = {"parameters": self.model.get_params(), "best_weighted_logloss": study.best_value,
                         "trials": [{"number": t.number, "value": t.value, "params": t.params} for t in study.trials],
                         "weights": list(weights), "train_n": len(y), "selection_n": len(yv), "calibration_n": len(yc),
                         "calibration": "sigmoid_unweighted" if self.calibrator else "odds_correction_only_single_class_calibration"}
        if self.calibrator:
            self.metadata["calibration_slope"] = float(self.calibrator.coef_[0, 0])
            self.metadata["calibration_intercept"] = float(self.calibrator.intercept_[0])
        return self

    def raw(self, X):
        if self.constant is not None:
            return np.full(len(X), self.constant)
        return undo_weighting(self.model.predict_proba(X)[:, 1], *self.weights)

    def predict(self, X):
        p = self.raw(X)
        if self.calibrator is not None:
            p = self.calibrator.predict_proba(logit(np.clip(p, 1e-8, 1-1e-8))[:, None])[:, 1]
        return np.clip(p, 1e-8, 1-1e-8)


class RiskModel:
    def fit(self, train, selection, calibration, lam, seed, trials=20, threads=2):
        train.require("alert", "downstream")
        selection.require("selection")
        calibration.require("calibration")
        self.encoder = Encoder().fit(train)
        X, Xv, Xc = [self.encoder.transform(p.X) for p in (train, selection, calibration)]
        self.model = ProbabilityModel().fit(X, train.y, Xv, selection.y, Xc, calibration.y,
                                            seed, trials, threads, (1.0, lam))
        self.metadata = self.model.metadata
        return self

    def predict(self, X):
        return self.model.predict(self.encoder.transform(X))


class WorkerModels:
    def fit(self, train, selection, calibration, observations, experts, seed, trials=20, threads=2):
        train.require("downstream")
        selection.require("selection")
        calibration.require("calibration")
        self.experts = experts
        self.encoder = Encoder().fit(train)
        inputs = []
        for part, (worker, decision) in zip((train, selection, calibration), observations):
            X = self.encoder.transform(part.X)
            X["worker_id"] = pd.Categorical(worker, categories=range(1, experts + 1))
            inputs.append((X, part.y, np.asarray(decision)))
        self.models, self.rates, self.metadata = {}, {}, {}
        for name, label in (("fn", 1), ("fp", 0)):
            data = [(X.loc[y == label], (d[y == label] != label).astype(int)) for X, y, d in inputs]
            X, z = data[0]
            wp = len(z) / (2 * max(int(z.sum()), 1))
            wn = len(z) / (2 * max(int((1-z).sum()), 1))
            model = ProbabilityModel().fit(X, z, *data[1], *data[2], seed + label,
                                           trials, threads, (wp, wn))
            self.models[name] = model
            self.metadata[name] = model.metadata
            # Only the observed training labels, with Jeffreys smoothing.
            wids = X.worker_id.to_numpy()
            self.rates[name] = np.array([(z[wids == i].sum() + 0.5) / ((wids == i).sum() + 1)
                                         for i in range(1, experts + 1)])
        return self

    def predict(self, X, automated_decision, constant=False):
        frame = self.encoder.transform(X)
        fn, fp = [np.empty((len(X), self.experts + 1)) for _ in range(2)]
        # For deterministic h(x), conditional FN/FP are exactly 1-h(x), h(x).
        fn[:, 0], fp[:, 0] = 1 - automated_decision, automated_decision
        for i in range(1, self.experts + 1):
            frame["worker_id"] = pd.Categorical(np.full(len(X), i), categories=range(1, self.experts + 1))
            for name, out in (("fn", fn), ("fp", fp)):
                out[:, i] = self.rates[name][i - 1] if constant else self.models[name].predict(frame)
        return fn, fp


def alert_threshold(scores, rate):
    if not 0 < rate < 1 or not len(scores):
        raise ValueError("Nonempty validation scores and 0 < rate < 1 required")
    return float(np.quantile(scores, 1 - rate, method="higher"))
