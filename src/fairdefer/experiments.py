"""Paired, resumable experiments with raw decisions and explicit failure records."""
from dataclasses import asdict, replace
from itertools import product
import json
from pathlib import Path
import time
import multiprocessing
from concurrent.futures import ProcessPoolExecutor

import joblib
import numpy as np
import pandas as pd

from .baselines import pointwise
from .data import load_baf, temporal_split, validation_halves, Partition, ProtocolError, validate_baf_protocol
from .experts import SyntheticExperts, capacities
from .groups import protected_groups
from .metrics import evaluate, calibration
from .models import RiskModel, WorkerModels, alert_threshold
from .routing import Fairness, NoFeasibleAssignment, expected_cost, solve
from .utils import seed_for, digest, json_write, environment


def initialize(cfg):
    out = Path(cfg["output"])
    out.mkdir(parents=True, exist_ok=True)
    source = {str(p): digest(p) for p in sorted(Path("src/fairdefer").glob("*.py"))}
    manifest = {"config": cfg, "data_sha256": digest(cfg["data"]), "source_sha256": source,
                "environment": environment(), "ci_method": "Student t, two-sided 95%, independent trial means",
                "trial_unit": "independent model/expert/capacity/batch seeds on fixed temporal data",
                "expert_labels": "simulated conditional-error observations"}
    path = out / "manifest.json"
    if path.exists():
        previous = json.loads(path.read_text())
        for key in ("config", "data_sha256", "source_sha256", "environment"):
            if previous[key] != manifest[key]:
                raise RuntimeError(f"Changed {key}: use a new output directory; cannot mix runs")
    else:
        json_write(path, manifest)
    df = load_baf(cfg["data"])
    if cfg.get("dataset_kind") == "baf":
        validate_baf_protocol(df, cfg["splits"])
    return out, temporal_split(df, cfg["splits"])


def subset(part, mask):
    return Partition(part.frame.loc[mask].copy(), part.role)


def scenario_key(trial, ar, lam, expert_count):
    return f"t{trial:02d}_ar{ar}_l{lam}_j{expert_count}"


def planned_training(cfg):
    plans = []
    for trial in range(cfg["trials"]):
        for ar, lam in product(cfg["alert_rates"], cfg["lambdas"]):
            plans.append((trial, ar, lam, cfg["experts"]))
        for team in cfg["scalability"]["experts"]:
            plan = (trial, 0.15, 0.057, team)
            if plan not in plans:
                plans.append(plan)
    return plans


def train_scenario(cfg, parts, out, trial, ar, lam, expert_count):
    """Receives training and month-6 partitions only; no test partition."""
    if "test" in parts:
        raise ProtocolError("Training orchestration must not receive the test partition")
    seed = seed_for(cfg["seed"], "trial", trial)
    key = scenario_key(trial, ar, lam, expert_count)
    folder = out / "models" / key
    if (folder / "training_complete.json").exists():
        return
    if (out / "frozen.json").exists():
        raise ProtocolError("Refitting after freeze is forbidden; start a new preregistered study")
    folder.mkdir(parents=True, exist_ok=True)
    selection, calibrate = validation_halves(parts["validation"], seed_for(seed, "validation"))
    options = dict(trials=cfg["optuna_trials"], threads=cfg["model_threads"])
    # Same trial/lambda models are shared across alert rates and team sizes.
    shared = out / "models" / f"shared_t{trial:02d}_l{lam}"
    shared.mkdir(parents=True, exist_ok=True)
    if (shared / "fitted.joblib").exists():
        common_models = joblib.load(shared / "fitted.joblib")
        alert, automated_model = common_models["alert"], common_models["automated"]
    else:
        print(f"TRAIN upstream t={trial} lambda={lam} months={cfg['splits']['alert']}", flush=True)
        alert = RiskModel().fit(parts["alert"], selection, calibrate, lam, seed_for(seed, "alert"), **options)
        print(f"TRAIN automated t={trial} lambda={lam} months={cfg['splits']['downstream']}", flush=True)
        automated_model = RiskModel().fit(parts["downstream"], selection, calibrate, lam, seed_for(seed, "risk"), **options)
        joblib.dump({"alert": alert, "automated": automated_model}, shared / "fitted.joblib")
    threshold = alert_threshold(alert.predict(selection.X), ar)
    experts = SyntheticExperts(expert_count, seed_for(seed, "experts")).fit(parts["downstream"])
    hems = [subset(p, alert.predict(p.X) >= threshold) for p in (parts["downstream"], selection, calibrate)]
    obs = [experts.observations(p, seed_for(seed, "observations")) for p in hems]
    if not cfg["restricted_labels"]:
        # Explicit full-annotation alternative, with identical per-case features.
        expanded, obs = [], []
        for p in hems:
            labels = experts.decisions(p.X, p.y)
            expanded.append(Partition(p.frame.iloc[np.repeat(np.arange(len(p.frame)), expert_count)].copy(), p.role))
            obs.append((np.tile(np.arange(1, expert_count + 1), len(p.frame)), labels.ravel()))
        hems = expanded
    print(f"TRAIN HEM {key} training_alerts={len(hems[0].frame)}", flush=True)
    hem = WorkerModels().fit(*hems, obs, expert_count, seed_for(seed, "hem"), **options)
    for p, (o, d) in zip(hems, obs):
        pd.DataFrame({"case_id": p.frame.index, "observed_worker": o, "decision": d,
                      "label": p.y, "month": p.frame.month.to_numpy()}).to_parquet(folder / f"observations_{p.role}.parquet", index=False)
    json_write(folder / "parameters.json", {"seed": seed, "alert_risk": alert.metadata,
               "automated_worker": automated_model.metadata, "hem": hem.metadata, "threshold": threshold,
               "expert_parameters": vars(experts), "training_months": cfg["splits"], "worker_rates": hem.rates,
               "fit_provenance": {"upstream": sorted(parts['alert'].frame.month.unique().tolist()),
                   "downstream": sorted(parts['downstream'].frame.month.unique().tolist()),
                   "selection": sorted(selection.frame.month.unique().tolist()),
                   "calibration": sorted(calibrate.frame.month.unique().tolist())}})
    joblib.dump({"alert": alert, "automated": automated_model, "hem": hem, "experts": experts,
                 "threshold": threshold}, folder / "fitted.joblib")
    json_write(folder / "training_complete.json", {"fitted_sha256": digest(folder / "fitted.joblib"),
               "parameters_sha256": digest(folder / "parameters.json"), "test_accessed": False})
    print(f"TRAIN complete {key}", flush=True)


_training_context = None
_evaluation_context = None


def _train_family(family):
    cfg, parts, out = _training_context
    for plan in family:
        train_scenario(cfg, parts, out, *plan)


def freeze_pipeline(cfg, parts, out):
    global _training_context
    path = out / "frozen.json"
    if path.exists():
        return json.loads(path.read_text())
    plans = planned_training(cfg)
    training_parts = {k: v for k, v in parts.items() if k != "test"}
    families = {}
    for plan in plans:
        families.setdefault((plan[0], plan[2]), []).append(plan)
    _training_context = (cfg, training_parts, out)
    workers = cfg.get("training_workers", 1)
    print(f"FREEZE preparation: {len(plans)} model scenarios; test remains locked", flush=True)
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("fork")) as pool:
            list(pool.map(_train_family, families.values()))
    else:
        for family in families.values():
            _train_family(family)
    _training_context = None
    files = {}
    for plan in plans:
        folder = out / "models" / scenario_key(*plan)
        for name in ("fitted.joblib", "parameters.json"):
            files[str((folder / name).relative_to(out))] = digest(folder / name)
    frozen = {"manifest_sha256": digest(out / "manifest.json"), "files": files,
              "validation_months": cfg["splits"]["validation"], "test_months": cfg["splits"]["test"],
              "fairness_selection": "fixed a priori; all grid points predeclared; no test selection",
              "evaluation_order": ["main", "ablation", "groups", "capacities", "pareto", "scalability"],
              "test_labels_accessed": False}
    json_write(path, frozen)
    print("FROZEN: every model, threshold and experimental setting fixed; final evaluation may begin", flush=True)
    return frozen


def unlock_test(cfg, parts, out):
    path = out / "frozen.json"
    if not path.exists():
        raise ProtocolError("Entire pipeline must be frozen before final evaluation")
    frozen = json.loads(path.read_text())
    if frozen["manifest_sha256"] != digest(out / "manifest.json"):
        raise ProtocolError("Manifest changed after freeze")
    parts["test"].test_unlocked = True
    if not (out / "processed/split_statistics.csv").exists():
        split_rows, month_rows = [], []
        for role, part in parts.items():
            y = part.y
            split_rows.append({"split": role, "months": ",".join(map(str,cfg['splits'][role])),
                               "n": len(y), "fraud_n": int(y.sum()), "fraud_prevalence": float(y.mean())})
            for month, frame in part.frame.groupby("month"):
                month_rows.append({"month": int(month), "split": role, "n": len(frame),
                                   "fraud_n": int(frame.fraud_bool.sum()), "fraud_prevalence": float(frame.fraud_bool.mean())})
        (out / "processed").mkdir(exist_ok=True)
        pd.DataFrame(split_rows).to_csv(out / "processed/split_statistics.csv", index=False)
        pd.DataFrame(month_rows).sort_values("month").to_csv(out / "processed/month_statistics.csv", index=False)


def prepare_scenario(cfg, parts, out, trial, ar, lam, expert_count):
    unlock_test(cfg, parts, out)
    seed = seed_for(cfg["seed"], "trial", trial)
    key = scenario_key(trial, ar, lam, expert_count)
    folder = out / "models" / key
    bundle_path = folder / "test_inputs.joblib"
    if bundle_path.exists():
        return joblib.load(bundle_path)
    frozen = json.loads((out / "frozen.json").read_text())
    fitted_path = folder / "fitted.joblib"
    if digest(fitted_path) != frozen["files"][str(fitted_path.relative_to(out))]:
        raise ProtocolError("Fitted pipeline changed after freeze")
    fitted = joblib.load(fitted_path)
    alert, automated_model, hem, experts = [fitted[k] for k in ("alert", "automated", "hem", "experts")]
    threshold = fitted["threshold"]
    test = parts["test"]
    mask = alert.predict(test.X) >= threshold
    if not mask.any():
        raise ValueError("No test alerts at validation-derived threshold")
    X = test.X.loc[mask]
    p_all = alert.predict(test.X)
    p = p_all[mask]
    automated = (automated_model.predict(X) >= lam / (1 + lam)).astype(np.int8)
    fn, fp = hem.predict(X, automated)
    rfn, rfp = hem.predict(X, automated, constant=True)
    # Evaluation-only values are stored separately from router inputs.
    decisions = np.column_stack([automated, experts.decisions(X, test.y[mask])])
    bundle = {"seed": seed, "key": key, "ids": X.index.to_numpy(), "X": X,
              "p": p, "fn": fn, "fp": fp, "rates_fn": rfn, "rates_fp": rfp,
              "y_eval": test.y[mask], "decisions_eval": decisions, "threshold": threshold,
              "total_test_n": len(test.frame), "unalerted_fn_eval": int(test.y[~mask].sum()),
              "achieved_alert_rate": float(mask.mean())}
    calibration_rows = []
    for grouping in cfg["groupings"]:
        g_all = protected_groups(test.X, grouping, cfg["age_cutoff"], seed_for(seed, "groups"))
        for scope, keep in (("all_test", np.ones(len(test.frame), bool)), ("alerts", mask)):
            for g in np.unique(g_all):
                keep_g = keep & (g_all == g)
                calibration_rows.append({"trial": trial, "seed": seed, "alert_rate": ar,
                    "lambda": lam, "experts": expert_count, "grouping": grouping, "scope": scope,
                    "group": int(g), **calibration(test.y[keep_g], p_all[keep_g])})
    pd.DataFrame(calibration_rows).to_csv(folder / "calibration.csv", index=False)
    joblib.dump(bundle, bundle_path)
    json_write(folder / "evaluation_receipt.json", {"frozen_sha256": digest(out / "frozen.json"),
               "bundle_sha256": digest(bundle_path), "test_months": cfg["splits"]["test"]})
    return bundle


def methods_for(cfg, experiment):
    base = Fairness(**cfg["fairness"])
    if experiment in ("main", "groups", "capacities", "restricted"):
        if experiment == "main":
            yield from [(m, Fairness()) for m in ("FR", "OC", "Random", "OvA", "DeCCaF", "WorkerRates")]
            yield "FairDefer-0.02", replace(base, eo=0.02)
        else:
            yield "DeCCaF", Fairness()
        yield "FairDefer-0.05", replace(base, eo=0.05)
    elif experiment == "ablation":
        no_eo = replace(base, eo=None, deferral=None, concentration=None, cost=None)
        yield "DeCCaF", no_eo
        yield "Only Def", replace(no_eo, deferral=base.deferral)
        yield "Only Cost", replace(no_eo, cost=0.02)
        yield "Only Conc", replace(no_eo, concentration=base.concentration)
        yield "All", replace(no_eo, deferral=base.deferral, cost=0.02, concentration=base.concentration)
    elif experiment == "pareto":
        yield "DeCCaF", Fairness()
        for d, c, a in product(cfg["pareto"]["deferral"], cfg["pareto"]["cost"], cfg["pareto"]["concentration"]):
            yield f"Pareto-d{d}-c{c}-a{a}", replace(base, deferral=d, cost=c, concentration=a)
    elif experiment == "scalability":
        yield "FairDefer-0.05", base
    else:
        raise ValueError(experiment)


def run_trial(cfg, bundle, out, experiment, trial, ar, lam, grouping, regime, batch_size, method, fair):
    seed = bundle["seed"]
    n, w = bundle["fn"].shape
    key = f"{bundle['key']}_{grouping}_{regime}_n{batch_size}_{method.replace(' ', '-')}"
    folder = out / "raw" / experiment / key
    if (folder / "trial.csv").exists():
        return
    folder.mkdir(parents=True, exist_ok=True)
    group = protected_groups(bundle["X"], grouping, cfg["age_cutoff"], seed_for(seed, "groups"))
    order = np.random.default_rng(seed_for(seed, "batches")).permutation(n)
    if experiment == "scalability":
        if n < batch_size:
            raise ValueError(f"Need {batch_size} distinct test alerts for scalability; have {n}")
        order = order[:batch_size]
    all_assignments = np.full(n, -1, int)
    logs, solver_logs, prediction_rows = [], [], []
    common = {"experiment": experiment, "trial": trial, "seed": seed, "scenario": key,
              "method": method, "alert_rate": ar, "lambda": lam, "grouping": grouping,
              "capacity_regime": regime, "batch_size": batch_size, "experts": w - 1,
              "epsilon_eo": fair.eo, "epsilon_def": fair.deferral, "epsilon_cost": fair.cost,
              "alpha_consult": fair.concentration, "soft": fair.soft,
              "achieved_alert_rate": bundle["achieved_alert_rate"]}
    fn = bundle["rates_fn"] if method == "WorkerRates" else bundle["fn"]
    fp = bundle["rates_fp"] if method == "WorkerRates" else bundle["fp"]
    for batch, start in enumerate(range(0, len(order), batch_size)):
        idx = order[start:start + batch_size]
        p, fnb, fpb, g = bundle["p"][idx], fn[idx].copy(), fp[idx].copy(), group[idx]
        h = capacities(len(idx), w - 1, seed_for(seed, "capacity", batch, batch_size, regime), regime)
        if method == "FR":
            fnb[:, 0], fpb[:, 0] = 0, 1
        costs = expected_cost(p, fnb, fpb, lam)
        started = time.perf_counter()
        try:
            if method in ("OC", "FR", "OvA", "Random"):
                a = pointwise(costs, h, method, seed_for(seed, "random", batch))
                meta = {"solver_status": "NOT_APPLICABLE", "solver_runtime": 0.0,
                        "total_runtime": time.perf_counter()-started, "feasible": True, "optimal": False,
                        "optimality_gap": None, "objective": None, "best_bound": None,
                        "expected_assignment_cost": float(costs[np.arange(len(idx)), a].sum()),
                        "slack_values": {}, "actual_violations": {}}
            else:
                hint = pointwise(costs, h)
                a, meta = solve(p, fnb, fpb, g, h, lam, fair, **cfg["solver"],
                                seed=seed_for(seed, "solver", batch), hint=hint)
        except NoFeasibleAssignment as error:
            meta = error.metadata
            solver_logs.append({"batch": batch, "capacities": h, **meta})
            unavailable = {k: np.nan for k in ("cost_per100", "delta_eo", "delta_def", "delta_cost", "delta_conc",
                "expected_eo", "realised_eo", "optimality_gap", "slack_eo", "slack_def", "slack_cost",
                "expected_assignment_cost", "objective", "best_bound")}
            logs.append({**common, **unavailable, "batch": batch, "n": len(idx), **{k: v for k, v in meta.items() if not isinstance(v, dict)}})
            pd.DataFrame(logs).to_csv(folder / "batches.csv", index=False)
            json_write(folder / "solver.json", solver_logs)
            continue
        all_assignments[idx] = a
        decisions = bundle["decisions_eval"][idx].copy()
        if method == "FR":
            decisions[:, 0] = 1
        metric = evaluate(bundle["y_eval"][idx], decisions, a, g, p, fnb, lam, fair.delta, fair.min_mass)
        flatmeta = {k: v for k, v in meta.items() if not isinstance(v, dict)}
        for name in ("eo", "def", "cost"):
            flatmeta["slack_" + name] = sum(v for k, v in meta["slack_values"].items() if k.startswith(name + ":"))
        logs.append({**common, "batch": batch, **metric, **flatmeta})
        solver_logs.append({"batch": batch, "capacities": h, **meta})
        prediction_rows.append(pd.DataFrame({"case_id": bundle["ids"][idx], "batch": batch,
            "group": g, "worker": a, "decision": decisions[np.arange(len(idx)), a],
            "label_eval": bundle["y_eval"][idx], "p_hat": p,
            "estimated_fn": fnb[np.arange(len(idx)), a], "estimated_fp": fpb[np.arange(len(idx)), a],
            "expected_cost": costs[np.arange(len(idx)), a]}))
        # Checkpoint batch evidence even if a later solve/process fails.
        pd.DataFrame(logs).to_csv(folder / "batches.csv", index=False)
        json_write(folder / "solver.json", solver_logs)
    complete = bool((all_assignments[order] >= 0).all())
    batch_frame = pd.DataFrame(logs)
    batch_frame.to_csv(folder / "batches.csv", index=False)
    json_write(folder / "solver.json", solver_logs)
    if prediction_rows:
        pd.concat(prediction_rows, ignore_index=True).to_parquet(folder / "assignments.parquet", index=False)
    unavailable = {k: np.nan for k in ("cost_per100", "delta_eo", "delta_def", "delta_cost", "delta_conc",
        "expected_eo", "realised_eo", "optimality_gap", "slack_eo", "slack_def", "slack_cost", "expected_assignment_cost")}
    trial_row = {**common, **unavailable, "complete": complete, "n": len(order),
                 "feasible_fraction": float(batch_frame.feasible.mean()),
                 "optimal_fraction": float(batch_frame.optimal.mean()),
                 "solver_runtime": float(batch_frame.solver_runtime.sum())}
    if complete:
        decisions = bundle["decisions_eval"][order].copy()
        fneval = fn[order].copy()
        if method == "FR":
            decisions[:, 0], fneval[:, 0] = 1, 0
        trial_row.update(evaluate(bundle["y_eval"][order], decisions, all_assignments[order],
                                 group[order], bundle["p"][order], fneval, lam, fair.delta, fair.min_mass))
        if experiment != "scalability":
            trial_row["stream_cost_per100"] = (trial_row["cost_per100"] * n + 100 * bundle["unalerted_fn_eval"]) / bundle["total_test_n"]
        for s in ("eo", "def", "cost"):
            trial_row["slack_" + s] = float(batch_frame["slack_" + s].sum())
        trial_row["expected_assignment_cost"] = float(batch_frame.expected_assignment_cost.sum())
        trial_row["optimality_gap"] = batch_frame.optimality_gap.max()
    pd.DataFrame([trial_row]).to_csv(folder / "trial.csv", index=False)
    print(f"{experiment} {key}: complete={complete}, cost={trial_row.get('cost_per100', 'NA')}", flush=True)


def _evaluate_plan(plan):
    cfg, parts, out, experiment, groupings, capacity_regimes, sizes = _evaluation_context
    trial, ar, lam, team = plan
    bundle = prepare_scenario(cfg, parts, out, trial, ar, lam, team)
    for grouping, capacity_regime, size, (method, fair) in product(groupings, capacity_regimes, sizes, methods_for(cfg, experiment)):
        run_trial(cfg, bundle, out, experiment, trial, ar, lam, grouping, capacity_regime, size, method, fair)


def run(cfg, experiment):
    global _evaluation_context
    out, parts = initialize(cfg)
    freeze_pipeline(cfg, parts, out)
    if experiment == "freeze":
        return
    unlock_test(cfg, parts, out)
    if experiment == "scalability":
        # Fix a declared representative regime; do not select by test performance.
        regimes = [(0.15, 0.057)]
        sizes = cfg["scalability"]["batch_sizes"]
        teams = cfg["scalability"]["experts"]
    else:
        regimes = list(product(cfg["alert_rates"], cfg["lambdas"]))
        sizes, teams = [cfg["batch_size"]], [cfg["experts"]]
    groupings = cfg["groupings"] if experiment == "groups" else ["age"]
    capacities_regimes = cfg["capacity_regimes"] if experiment == "capacities" else ["balanced"]
    plans = [(trial, ar, lam, team) for trial in range(cfg["trials"]) for (ar,lam),team in product(regimes,teams)]
    _evaluation_context = (cfg, parts, out, experiment, groupings, capacities_regimes, sizes)
    workers = cfg.get("evaluation_workers",1)
    if workers > 1:
        with ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("fork")) as pool:
            list(pool.map(_evaluate_plan, plans))
    else:
        for plan in plans:
            _evaluate_plan(plan)
    _evaluation_context = None
    failures = []
    for path in (out / "raw" / experiment).glob("*/trial.csv"):
        frame = pd.read_csv(path)
        if not frame.complete.all():
            failures.append(str(path))
    if failures:
        raise RuntimeError(f"Failed scenarios retained (not eligible for complete-case paper claims): {failures}")
