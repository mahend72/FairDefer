"""Feature-dependent synthetic conditional-error environment, never an oracle router."""
import numpy as np
from scipy.special import expit

FEATURES = ["customer_age", "income", "credit_risk_score", "name_email_similarity",
            "velocity_24h", "session_length_in_minutes"]


def uniform_by_id(ids, seed, worker):
    """SplitMix64: predictions invariant to batching, row order, and querying subsets."""
    with np.errstate(over="ignore"):
        z = np.asarray(ids, dtype=np.uint64) + np.uint64(seed) + np.uint64(worker + 1) * np.uint64(0x9E3779B97F4A7C15)
        z = (z ^ (z >> 30)) * np.uint64(0xBF58476D1CE4E5B9)
        z = (z ^ (z >> 27)) * np.uint64(0x94D049BB133111EB)
        z ^= z >> 31
    return (z >> 11).astype(float) * (1.0 / 2**53)


class SyntheticExperts:
    def __init__(self, count=25, seed=0):
        self.count, self.seed = count, seed
        rng = np.random.default_rng(seed)
        # Independent per-worker parameter draws; increasing J preserves prefix.
        params = rng.normal(size=(count, 2 * len(FEATURES) + 3))
        self.fn_intercept = -1.1 + 0.65 * params[:, 0]
        self.fp_intercept = -2.3 + 0.65 * params[:, 1]
        self.threshold = 0.4 * params[:, 2]
        self.fn_weights = 0.5 * params[:, 3:3 + len(FEATURES)]
        self.fp_weights = 0.5 * params[:, 3 + len(FEATURES):]

    def fit(self, part):
        part.require("downstream")
        x = part.X[FEATURES].to_numpy(float)
        self.median = np.nanmedian(x, axis=0)
        self.mean = np.nanmean(x, axis=0)
        self.std = np.maximum(np.nanstd(x, axis=0), 1e-6)
        return self

    def error_probabilities(self, X):
        x = X[FEATURES].to_numpy(float)
        x = np.where(np.isfinite(x), x, self.median)
        z = np.clip((x - self.mean) / self.std, -4, 4)
        fn = expit(z @ self.fn_weights.T + self.fn_intercept + self.threshold)
        fp = expit(z @ self.fp_weights.T + self.fp_intercept - self.threshold)
        return fn, fp

    def decisions(self, X, y):
        """Ground truth used ONLY to simulate observations/evaluate final decisions."""
        fn, fp = self.error_probabilities(X)
        u = np.column_stack([uniform_by_id(X.index, self.seed, i + 1) for i in range(self.count)])
        return np.where(np.asarray(y)[:, None] == 1, u >= fn, u < fp).astype(np.int8)

    def observations(self, part, seed):
        part.require("downstream", "selection", "calibration")
        o = (uniform_by_id(part.frame.index, seed, 0) * self.count).astype(int)
        decisions = self.decisions(part.X, part.y)
        return o + 1, decisions[np.arange(len(o)), o]


def capacities(n, experts, seed, regime="balanced"):
    rng = np.random.default_rng(seed)
    if regime == "balanced":
        weights = rng.uniform(0.75, 1.25, experts)
    elif regime == "skewed":
        weights = rng.lognormal(0, 1.0, experts)
    else:
        raise ValueError(regime)
    budget = int(np.floor(n * experts / (experts + 1)))
    raw = budget * weights / weights.sum()
    h = np.floor(raw).astype(int)
    h[np.argsort(-(raw - h), kind="stable")[:budget - h.sum()]] += 1
    assert h.sum() == budget and (h >= 0).all()
    return h
