"""Post-evaluation audit. Never fits models, changes settings, or reruns routing.

Kept outside the frozen experiment source tree so verification can be tightened
while a preregistered study runs. All verifier/script hashes are separately saved.
"""
import argparse
from collections import Counter
from itertools import product
import hashlib
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

import joblib
import numpy as np
import pandas as pd

from fairdefer.experiments import methods_for, planned_training, scenario_key
from fairdefer.experts import capacities
from fairdefer.groups import protected_groups
from fairdefer.metrics import confidence_interval, evaluate, calibration
from fairdefer.baselines import pointwise
from fairdefer.routing import expected_tpr
from fairdefer.reporting import KEYS, audit_manuscript
from fairdefer.utils import digest, json_write, seed_for

PHASES = ("main", "ablation", "groups", "capacities", "pareto", "scalability")
CI = ("Two-sided Student-t: mean +/- t(0.975,n-1) * sample_sd(ddof=1)/sqrt(n). "
      "n=25 and df=24 for a complete finite metric. Undefined metrics retain missing counts; "
      "n<25 is not labelled a complete 25-observation CI. Trials vary simulation, model fitting, "
      "validation partition, capacities and batching on the same BAF dataset. These intervals "
      "are conditional simulation/training uncertainty, not independently sampled datasets "
      "or population-level uncertainty about real human reviewers.")


def solver_inventory(out, limit, phase=None):
    """Includes partial scenarios without trial.csv; never infer success from absence."""
    rows = []
    if phase is not None and phase not in PHASES:
        raise ValueError("Unknown audit phase")
    for path in sorted(Path(out).glob(f"raw/{phase or '*'}/*/solver.json")):
        for log in json.loads(path.read_text()):
            status = log["solver_status"]
            nonoptimal = status in ("FEASIBLE", "UNKNOWN")
            reached = nonoptimal and log["solver_runtime"] >= limit
            slacks = log.get("slack_values", {})
            violations = log.get("actual_violations", {})
            rows.append({"experiment":path.parent.parent.name, "scenario":path.parent.name,
                "batch":log["batch"], "solver_status":status, "feasible":log["feasible"],
                "optimal":log["optimal"], "runtime_seconds":log["solver_runtime"],
                "time_limit_seconds":limit, "timeout_by_runtime_rule":reached,
                "termination_reason_unknown":nonoptimal and not reached,
                "nonoptimal_feasible":status=="FEASIBLE", "infeasible":status=="INFEASIBLE",
                "unknown_without_incumbent":status=="UNKNOWN" and not log["feasible"],
                "model_invalid":status=="MODEL_INVALID",
                "slack_used":any(v>0 for v in slacks.values()),
                "continuous_violation":any(v>1e-12 for v in violations.values()),
                "slack_values":json.dumps(slacks,sort_keys=True),
                "actual_violations":json.dumps(violations,sort_keys=True),
                "optimality_gap":log.get("optimality_gap"), "best_bound":log.get("best_bound"),
                "expected_assignment_cost":log.get("expected_assignment_cost"),
                "objective_including_penalty":log.get("objective"),
                "has_trial_record":(path.parent/"trial.csv").exists(), "artifact":str(path)})
    counts={"solver_batches":len(rows), "skipped_scenarios":0,
            "recorded_status_counts":dict(Counter(r["solver_status"] for r in rows)),
            "routing_solver_calls":sum(r["solver_status"] != "NOT_APPLICABLE" for r in rows),
            "proven_optimal_batches":sum(r["solver_status"] == "OPTIMAL" for r in rows)}
    for label in ("infeasible","timeout_by_runtime_rule","termination_reason_unknown",
                  "nonoptimal_feasible","unknown_without_incumbent","model_invalid",
                  "slack_used","continuous_violation"):
        subset=[r for r in rows if r[label]]
        counts[label+"_batches"]=len(subset)
        counts[label+"_scenarios"]=len({(r["experiment"],r["scenario"]) for r in subset})
    return pd.DataFrame(rows),counts


def all_scenarios_accounted_for(verification):
    """Preservable evidence is not the same as complete metric coverage/publication."""
    return bool(verification["inputs_verified"]
                and not verification["missing_scenarios"]
                and not verification["unexpected_scenarios"]
                and verification["complete_scenarios"] + verification["failed_scenarios"]
                    == verification["expected_scenarios"])


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, default=str).encode()).hexdigest()


def expected_paths(cfg):
    """Exact identities, not merely counts, of every preregistered trial."""
    paths = set()
    for experiment in PHASES:
        regimes = [(0.15, 0.057)] if experiment == "scalability" else product(cfg["alert_rates"], cfg["lambdas"])
        teams = cfg["scalability"]["experts"] if experiment == "scalability" else [cfg["experts"]]
        sizes = cfg["scalability"]["batch_sizes"] if experiment == "scalability" else [cfg["batch_size"]]
        groups = cfg["groupings"] if experiment == "groups" else ["age"]
        caps = cfg["capacity_regimes"] if experiment == "capacities" else ["balanced"]
        for (ar, lam), trial, team, size, group, cap, (method, _) in product(
                list(regimes), range(cfg["trials"]), teams, sizes, groups, caps, list(methods_for(cfg, experiment))):
            key = scenario_key(trial, ar, lam, team)
            paths.add(f"raw/{experiment}/{key}_{group}_{cap}_n{size}_{method.replace(' ', '-')}/trial.csv")
    return paths


def check_pair_signatures(signatures):
    """Assignments may differ; the common experimental inputs must not."""
    if len(set(signatures)) > 1:
        raise ValueError("Paired routing policies used different inputs")


def check_saved_assignment(frame, bundle, idx, group, row):
    """Replay actual decisions and estimated errors against the shared bundle."""
    np.testing.assert_array_equal(frame.case_id, bundle["ids"][idx])
    np.testing.assert_array_equal(frame.group, group[idx])
    np.testing.assert_array_equal(frame.label_eval, bundle["y_eval"][idx])
    np.testing.assert_allclose(frame.p_hat, bundle["p"][idx], rtol=0, atol=1e-12)
    worker = frame.worker.to_numpy(dtype=int)
    if not frame.worker.eq(worker).all() or (worker < 0).any() or (worker >= bundle["fn"].shape[1]).any():
        raise ValueError("Invalid worker identity")
    mode = "rates_" if row.method == "WorkerRates" else ""
    fn = bundle[mode + "fn"][idx].copy()
    fp = bundle[mode + "fp"][idx].copy()
    decisions = bundle["decisions_eval"][idx].copy()
    if row.method == "FR":
        fn[:, 0], fp[:, 0], decisions[:, 0] = 0, 1, 1
    at = (np.arange(len(idx)), worker)
    np.testing.assert_array_equal(frame.decision, decisions[at])
    np.testing.assert_allclose(frame.estimated_fn, fn[at], rtol=0, atol=1e-12)
    np.testing.assert_allclose(frame.estimated_fp, fp[at], rtol=0, atol=1e-12)
    expected = bundle["p"][idx] * fn[at] + (1-bundle["p"][idx]) * row["lambda"] * fp[at]
    np.testing.assert_allclose(frame.expected_cost, expected, rtol=0, atol=1e-12)
    return decisions, fn, worker, expected


def compare_metrics(row, metrics):
    for name, actual in metrics.items():
        if name in row:
            np.testing.assert_allclose(row[name], actual, rtol=1e-9, atol=1e-10, equal_nan=True,
                                       err_msg=f"Expected/realised replay mismatch: {name}")


def verify_inputs(out, phase=None, audit_dir=None):
    """Audit all available trials; missing/failed scenarios are explicitly retained."""
    out = Path(out)
    if phase is not None and phase not in PHASES:
        raise ValueError("Unknown input-audit phase")
    audit = Path(audit_dir) if audit_dir is not None else out / "audit"
    audit.mkdir(exist_ok=True, parents=True)
    manifest = json.loads((out / "manifest.json").read_text())
    cfg = manifest["config"]
    evidence = {str(out / "manifest.json"): digest(out / "manifest.json")}
    errors, records, alerts, attempts, paired = [], [], [], [], {}
    eo_eligibility,workload,baseline_checks=[],[],Counter()
    expected = expected_paths(cfg)
    if phase:
        expected = {p for p in expected if p.startswith(f"raw/{phase}/")}
    observed = {str(p.relative_to(out)) for p in out.glob(f"raw/{phase or '*'}/*/trial.csv")}
    result = {"dataset_kind": cfg.get("dataset_kind"), "expected_scenarios": len(expected),
              "audit_scope": phase or "full_study",
              "observed_scenarios": len(observed), "missing_scenarios": sorted(expected-observed),
              "unexpected_scenarios": sorted(observed-expected), "complete_scenarios": 0,
              "failed_scenarios": 0, "errors": errors, "inputs_verified": False,
              "study_complete": False, "all_scenarios_accounted_for": False,
              "test_evaluation_started": (out / "frozen.json").exists()}
    if not (out / "frozen.json").exists():
        result["pending"] = "Pipeline has not frozen; no test labels inspected by this verifier."
        json_write(audit / "pairing_verification.json", result)
        return result

    def track(path):
        evidence[str(path)] = digest(path)
        return evidence[str(path)]

    frozen = json.loads((out / "frozen.json").read_text())
    frozen_hash = track(out / "frozen.json")
    if frozen["manifest_sha256"] != digest(out / "manifest.json"):
        errors.append("Manifest differs from freeze")
    if frozen.get("validation_months") != [6] or frozen.get("test_months") != [7] or frozen.get("test_labels_accessed") is not False:
        errors.append("Invalid pre-test freeze provenance")
    for name, sha in manifest["source_sha256"].items():
        if track(Path(name)) != sha:
            errors.append(f"Frozen experimental source changed: {name}")
    if track(Path(cfg["data"])) != manifest["data_sha256"]:
        errors.append("BAF data hash differs from manifest")
    if cfg["splits"] != {"alert": [0,1,2,3], "downstream": [4,5], "validation": [6], "test": [7]}:
        errors.append("Incorrect BAF temporal protocol")
    for name, sha in frozen["files"].items():
        if track(out / name) != sha:
            errors.append(f"Fitted artifact changed after freeze: {name}")

    # Read only non-label columns. Replay the threshold on month 6, never month 7.
    validation_chunks, month_chunks = [], []
    for chunk in pd.read_csv(cfg["data"], usecols=lambda c: c != "fraud_bool" and not c.startswith("Unnamed:"), chunksize=100000):
        month_chunks.append(chunk.month)
        validation_chunks.append(chunk.loc[chunk.month==6].drop(columns="month"))
    month_by_id = pd.concat(month_chunks)
    validation_X = pd.concat(validation_chunks)
    if set(month_by_id.unique()) != set(range(8)):
        errors.append("BAF temporal range is not exactly 0–7")
    threshold_cache = {}

    # Bundle-by-bundle traversal loads each potentially large array only once.
    for trial, ar, lam, team in planned_training(cfg):
        if phase is not None and phase != "scalability" and team != cfg["experts"]:
            continue
        key = scenario_key(trial, ar, lam, team)
        folder = out / "models" / key
        bundle_path = folder / "test_inputs.joblib"
        if not bundle_path.exists():
            continue
        try:
            receipt = json.loads((folder / "evaluation_receipt.json").read_text())
            track(folder / "evaluation_receipt.json")
            bundle_hash = track(bundle_path)
            if receipt != {"frozen_sha256": frozen_hash, "bundle_sha256": bundle_hash, "test_months": [7]}:
                raise ValueError("Invalid evaluation receipt")
            bundle = joblib.load(bundle_path)
            params = json.loads((folder / "parameters.json").read_text())
            fitted = joblib.load(folder / "fitted.joblib")
            completion=json.loads((folder/"training_complete.json").read_text())
            track(folder/"training_complete.json")
            if completion.get("test_accessed") is not False or completion["parameters_sha256"]!=digest(folder/"parameters.json") or completion["fitted_sha256"]!=digest(folder/"fitted.joblib"):
                raise ValueError("Completed training artifact differs from its pre-test receipt")
            seed = seed_for(cfg["seed"], "trial", trial)
            if bundle["seed"] != seed or params["seed"] != seed or bundle["key"] != key:
                raise ValueError("Trial seed or bundle key mismatch")
            if params["fit_provenance"] != {"upstream": [0,1,2,3], "downstream": [4,5], "selection": [6], "calibration": [6]}:
                raise ValueError("Incorrect training provenance")
            obs_hashes = {}
            for role, months in (("downstream", [4,5]), ("selection", [6]), ("calibration", [6])):
                path = folder / f"observations_{role}.parquet"
                obs_hashes[role] = track(path)
                obs = pd.read_parquet(path)
                if not obs.month.isin(months).all() or not obs.observed_worker.between(1,team).all():
                    raise ValueError("Expert observations outside permitted training/validation data")
                if cfg["restricted_labels"] and not obs.case_id.is_unique:
                    raise ValueError("More than one expert observed per restricted-label case")
                np.testing.assert_array_equal(month_by_id.loc[obs.case_id].to_numpy(), obs.month)
                if role == "downstream":
                    np.testing.assert_array_equal(fitted["hem"].encoder.fit_ids, obs.case_id)
            for name, months in (("alert", [0,1,2,3]), ("automated", [4,5])):
                np.testing.assert_array_equal(fitted[name].encoder.fit_ids, month_by_id.index[month_by_id.isin(months)])
            cache_key = (trial, lam)
            if cache_key not in threshold_cache:
                selection_ids = np.random.default_rng(seed_for(seed,"validation")).permutation(len(validation_X))[:len(validation_X)//2]
                scores = fitted["alert"].predict(validation_X.iloc[selection_ids])
                threshold_cache[cache_key] = {rate: float(np.quantile(scores,1-rate,method="higher")) for rate in cfg["alert_rates"]}
            np.testing.assert_allclose(params["threshold"], threshold_cache[cache_key][ar], rtol=0, atol=1e-12)
            np.testing.assert_array_equal(month_by_id.loc[bundle["ids"]], np.full(len(bundle["ids"]),7))
            if bundle["total_test_n"] != int(month_by_id.eq(7).sum()):
                raise ValueError("Test population count does not match month 7")
            np.testing.assert_allclose(bundle["threshold"], params["threshold"], atol=0, rtol=0)
            if not (bundle["p"] >= params["threshold"]).all():
                raise ValueError("Saved alert below frozen score threshold")
            if len(np.unique(bundle["ids"])) != len(bundle["ids"]):
                raise ValueError("Duplicate alert case IDs")
            achieved = len(bundle["ids"]) / bundle["total_test_n"]
            np.testing.assert_allclose(achieved, bundle["achieved_alert_rate"], rtol=0, atol=1e-12)
            calibration_path=folder/"calibration.csv"
            cal=pd.read_csv(calibration_path)
            track(calibration_path)
            if cal.duplicated(["grouping","scope","group"]).any() or not cal.seed.eq(seed).all():
                raise ValueError("Duplicate/mismatched group calibration records")
            for grouping in cfg["groupings"]:
                g=protected_groups(bundle["X"],grouping,cfg["age_cutoff"],seed_for(seed,"groups"))
                for scope,total in (("all_test",bundle["total_test_n"]),("alerts",len(bundle["ids"]))):
                    cal_scope=cal[(cal.grouping==grouping)&(cal.scope==scope)]
                    if cal_scope.empty or cal_scope.n.sum()!=total:
                        raise ValueError("Incomplete group calibration coverage")
                    if scope=="alerts":
                        for _,cr in cal_scope.iterrows():
                            mask=g==cr.group
                            compare_metrics(cr,calibration(bundle["y_eval"][mask],bundle["p"][mask]))
            alerts.append(dict(trial=trial, seed=seed, alert_rate=ar, **{"lambda": lam}, experts=team,
                requested_alert_rate=ar, realised_alert_rate=achieved, alerted_test_n=len(bundle["ids"]),
                total_test_n=bundle["total_test_n"], alerted_fraud_n=int(bundle["y_eval"].sum()),
                alerted_fraud_prevalence=float(bundle["y_eval"].mean()), threshold=params["threshold"],
                threshold_rule="month-6 selection score quantile(1-ar, method=higher); score>=threshold",
                validation_threshold_replayed=True,
                source_artifact=str(bundle_path)))
            model_evidence = {"bundle_sha256": bundle_hash, "observations": obs_hashes,
                              "parameters_sha256": digest(folder / "parameters.json")}
        except Exception as error:
            errors.append(f"{key}: {type(error).__name__}: {error}")
            continue

        paths = sorted(out.glob(f"raw/{phase or '*'}/{key}_*/trial.csv"))
        for path in paths:
            try:
                row = pd.read_csv(path).iloc[0]
                track(path)
                if int(row.trial) != trial or row.seed != seed or row.experts != team:
                    raise ValueError("Scenario seed/trial/team differs from bundle")
                if row.alert_rate != ar or row["lambda"] != lam:
                    raise ValueError("Scenario regime differs from bundle")
                canonical = f"{key}_{row.grouping}_{row.capacity_regime}_n{int(row.batch_size)}_{row.method.replace(' ', '-')}"
                if row.scenario != canonical or path.parent.name != canonical or path.parent.parent.name != row.experiment:
                    raise ValueError("Trial metadata does not match its scenario path")
                np.testing.assert_allclose(row.achieved_alert_rate, achieved, atol=1e-12, rtol=0)
                fair = dict(methods_for(cfg, row.experiment))[row.method]
                if bool(row.soft) != fair.soft:
                    raise ValueError("Soft-constraint setting differs from preregistered method")
                for field, value in (("epsilon_eo", fair.eo), ("epsilon_def", fair.deferral),
                                     ("epsilon_cost", fair.cost), ("alpha_consult", fair.concentration)):
                    np.testing.assert_allclose(row[field], np.nan if value is None else value, equal_nan=True)
                group = protected_groups(bundle["X"], row.grouping, cfg["age_cutoff"], seed_for(seed, "groups"))
                order = np.random.default_rng(seed_for(seed, "batches")).permutation(len(bundle["ids"]))
                size = int(row.batch_size)
                if row.experiment == "scalability":
                    order = order[:size]
                if row.n != len(order):
                    raise ValueError("Incorrect trial population size")
                logpath = path.parent / "solver.json"
                logs = json.loads(logpath.read_text())
                track(logpath)
                batchpath = path.parent / "batches.csv"
                batches = pd.read_csv(batchpath)
                track(batchpath)
                if [log["batch"] for log in logs] != list(range((len(order)+size-1)//size)):
                    raise ValueError("Missing/duplicate/out-of-order batch log")
                if batches.batch.tolist() != [log["batch"] for log in logs]:
                    raise ValueError("Batch CSV differs from solver log")
                assignment_path = path.parent / "assignments.parquet"
                assignment = pd.read_parquet(assignment_path) if assignment_path.exists() else pd.DataFrame()
                if assignment_path.exists():
                    track(assignment_path)
                    if not assignment.case_id.is_unique:
                        raise ValueError("Case assigned more than once")
                cap_log, success_idx = [], []
                for log in logs:
                    batch = log["batch"]
                    idx = order[batch*size:(batch+1)*size]
                    h = capacities(len(idx), team, seed_for(seed,"capacity",batch,size,row.capacity_regime), row.capacity_regime)
                    np.testing.assert_array_equal(h, log["capacities"])
                    cap_log.append(h.tolist())
                    status = log["solver_status"]
                    attempts.append({"source_artifact": str(logpath), "experiment": row.experiment,
                        "scenario": row.scenario, "trial": trial, "method": row.method, "batch": batch,
                        "solver_status": status, "feasible": log["feasible"], "optimal": log["optimal"],
                        "solver_runtime": log["solver_runtime"], "optimality_gap": log.get("optimality_gap"),
                        "time_limit_seconds": cfg["solver"]["time_limit"],
                        "time_limit_reached": log["solver_runtime"] >= cfg["solver"]["time_limit"],
                        "termination_note": "Nonoptimal status retained; CP-SAT status alone does not prove timeout",
                        "objective_including_penalty": log.get("objective"), "best_bound": log.get("best_bound"),
                        "slack_values": json.dumps(log.get("slack_values", {}), sort_keys=True)})
                    b_row = batches[batches.batch == batch].iloc[0]
                    if not log["feasible"]:
                        eo_eligibility.append({**{k:row[k] for k in KEYS},"trial":trial,"batch":batch,
                            "included":False,"reason":"no feasible assignment","n":len(idx)})
                        if not assignment.empty and assignment.batch.eq(batch).any():
                            raise ValueError("Infeasible batch has an assignment")
                        continue
                    success_idx.extend(idx)
                    frame = assignment[assignment.batch == batch]
                    dec, fn, workers, exp = check_saved_assignment(frame, bundle, idx, group, row)
                    if (np.bincount(workers, minlength=team+1)[1:] > h).any():
                        raise ValueError("Expert capacity exceeded")
                    compare_metrics(b_row, evaluate(bundle["y_eval"][idx], dec, workers, group[idx],
                                                    bundle["p"][idx], fn, lam, fair.delta, fair.min_mass))
                    compare_metrics(b_row, {"expected_assignment_cost": exp.sum()})
                    compare_metrics(log, {"expected_assignment_cost": exp.sum()})
                    if row.method in ("OC","FR","OvA","Random"):
                        fp_all=bundle["fp"][idx].copy()
                        if row.method=="FR":
                            fp_all[:,0]=1
                        costs=bundle["p"][idx,None]*fn+(1-bundle["p"][idx,None])*lam*fp_all
                        np.testing.assert_array_equal(workers,pointwise(costs,h,row.method,seed_for(seed,"random",batch)))
                        baseline_checks[row.method]+=1
                    elif row.method in ("DeCCaF","WorkerRates"):
                        if any(log["fairness"][k] is not None for k in ("eo","deferral","concentration","cost")):
                            raise ValueError("Utility-only baseline has fairness enabled")
                        if row.method=="WorkerRates":
                            for name in ("rates_fn","rates_fp"):
                                np.testing.assert_allclose(bundle[name][:,1:],np.broadcast_to(bundle[name][0,1:],bundle[name][:,1:].shape))
                        baseline_checks[row.method]+=1
                    tprs=expected_tpr(bundle["p"][idx],1-fn,workers,group[idx],fair.delta,fair.min_mass)
                    eligible=[g for g,value in tprs.items() if value["eligible"]]
                    reason="included"
                    if len(eligible)<2:
                        reason="fewer than two expected-mass-eligible groups"
                    elif any(not ((group[idx]==g)&(bundle["y_eval"][idx]==1)).any() for g in eligible):
                        reason="an eligible group has no realised positives"
                    elif not np.isfinite(b_row.expected_eo) or not np.isfinite(b_row.realised_eo):
                        reason="undefined expected or realised gap"
                    eo_eligibility.append({**{k:row[k] for k in KEYS},"trial":trial,"batch":batch,"n":len(idx),
                        "included":reason=="included","reason":reason,"expected_eo":b_row.expected_eo,
                        "realised_eo":b_row.realised_eo,"eligible_group_count":len(eligible)})
                    if row.experiment=="capacities":
                        loads=np.bincount(workers,minlength=team+1)
                        for worker in range(team+1):
                            capacity=int(h[worker-1]) if worker else None
                            workload.append({**{k:row[k] for k in KEYS},"trial":trial,"batch":batch,"worker":worker,
                                "load":int(loads[worker]),"capacity":capacity,
                                "utilization":float(loads[worker]/capacity) if capacity else None})
                    if any(v > 0 for v in log.get("slack_values", {}).values()) and log.get("fairness_satisfied_without_slack", False):
                        raise ValueError("Positive slack misreported as exact satisfaction")
                if bool(row.complete) != all(log["feasible"] for log in logs):
                    raise ValueError("Incorrect scenario completion flag")
                if len(assignment) != len(success_idx):
                    raise ValueError("Extra/missing saved assignments")
                if row.complete:
                    dec, fn, workers, exp = check_saved_assignment(assignment, bundle, order, group, row)
                    compare_metrics(row, evaluate(bundle["y_eval"][order], dec, workers, group[order],
                                                 bundle["p"][order], fn, lam, fair.delta, fair.min_mass))
                    compare_metrics(row, {"expected_assignment_cost": exp.sum()})
                    result["complete_scenarios"] += 1
                else:
                    if pd.notna(row.cost_per100):
                        raise ValueError("Failed trial has a reported realised trial cost")
                    result["failed_scenarios"] += 1
                signature = fingerprint({**model_evidence, "seed": seed, "ids": bundle["ids"][order].tolist(),
                    "groups": group[order].tolist(), "batch_size": size, "capacities": cap_log})
                pair_key = tuple(row[k] for k in KEYS if k != "method") + (trial,)
                paired.setdefault(pair_key, []).append(signature)
                records.append({"trial_artifact": str(path), "trial_sha256": digest(path),
                                "method": row.method, "input_sha256": signature, **model_evidence})
            except Exception as error:
                errors.append(f"{path}: {type(error).__name__}: {error}")
    for key, signatures in paired.items():
        try:
            check_pair_signatures(signatures)
        except ValueError as error:
            errors.append(f"{key}: {error}")
    result["inputs_verified"] = not errors and bool(records) and not result["unexpected_scenarios"]
    result["all_scenarios_accounted_for"] = all_scenarios_accounted_for(result)
    result["study_complete"] = bool(result["inputs_verified"] and not result["missing_scenarios"]
        and result["failed_scenarios"] == 0 and result["complete_scenarios"] == len(expected))
    result["verified_pair_groups"] = len(paired)
    result["solver_status_counts"] = dict(Counter(a["solver_status"] for a in attempts))
    result["pairing_definition"] = "Shared cases/order/groups/seed/bundle/expert parameters/observations/capacities; assignments need not match"
    result["baseline_exceptions"] = "WorkerRates intentionally changes error estimator, not observations; FR changes automated decision rule"
    pd.DataFrame(eo_eligibility).to_csv(audit/"eo_batch_eligibility.csv",index=False)
    pd.DataFrame(workload).to_csv(audit/"capacity_workloads.csv",index=False)
    json_write(audit/"baseline_integrity.json",{"passed":result["inputs_verified"],"checked_batches":dict(baseline_checks),
        "pointwise_check":"Exact deterministic replay on the same candidate costs, case order, seed and capacities",
        "global_check":"Frozen routing source plus fairness-disabled logs; no CP-SAT re-solve performed",
        "worker_rates_check":"Shared observations and bundle; constant human estimates; automation unchanged",
        "pairing_artifact":"paired_input_fingerprints.csv","errors":errors})
    for name, rows in (("paired_input_fingerprints", records), ("test_alerts", alerts), ("solver_attempts", attempts)):
        pd.DataFrame(rows).to_csv(audit / f"{name}.csv", index=False)
    json_write(audit / "input_evidence_sha256.json", evidence)
    result["evidence_sha256"] = digest(audit / "input_evidence_sha256.json")
    json_write(audit / "pairing_verification.json", result)
    return result


def verified_comparisons(trials, verification):
    if not verification.get("inputs_verified"):
        raise ValueError("Paired comparisons require verified common inputs")
    keys = [k for k in KEYS if k not in ("method", "experiment")]
    rows = []
    main = trials[trials.experiment == "main"]
    for key, group in main.groupby(keys, dropna=False):
        pivot = group[group.complete].pivot(index="trial", columns="method", values="cost_per100")
        for method, baseline in product(("FairDefer-0.02", "FairDefer-0.05"),
                                         ("FR", "OC", "Random", "OvA", "DeCCaF", "WorkerRates")):
            if method not in pivot or baseline not in pivot:
                continue
            pair = pivot[[method, baseline]].dropna()
            diff = pair[method] - pair[baseline]
            rows.append({**dict(zip(keys, key)), "method": method, "baseline": baseline,
                "paired_trials": len(pair), "trial_ids": json.dumps(pair.index.tolist()),
                "win_rate": float((diff < 0).mean()), "ties": int((diff == 0).sum()),
                **{"cost_difference_"+k: v for k,v in confidence_interval(diff).items()}})
    return pd.DataFrame(rows)


def md_table(frame):
    if frame.empty:
        return "Unavailable; no completed supporting artifact."
    def cell(x):
        if isinstance(x, float):
            return f"{x:.6g}" if np.isfinite(x) else "NA"
        return str(x).replace("|", "\\|").replace("\n", " ")
    return "\n".join(["| " + " | ".join(map(str, frame.columns)) + " |",
                       "|" + "---|"*len(frame.columns)] +
                      ["| " + " | ".join(cell(v) for v in row) + " |" for row in frame.itertuples(index=False, name=None)])


def read_csv(path):
    if not path.exists() or path.stat().st_size < 2:
        return pd.DataFrame()
    return pd.read_csv(path)


def claim_comparison(out, summary, pairs):
    """Never infer secondary-table scenarios from numerical similarity."""
    rows = []
    mapped = read_csv(out / "audit/main_claims.csv")
    for _, r in mapped.iterrows():
        actual = r.generated_value
        old = float(r.manuscript_value)
        rows.append({"Manuscript claim": r.claim, "Existing value": old, "Generated BAF value": actual,
                     "Difference": actual-old if pd.notna(actual) else np.nan,
                     "Supported?": r["match"], "Source artifact": r.source_artifact})
        if pd.notna(r.get("manuscript_ci95_half")):
            match = re.search(r"ar=([\d.]+), lambda=([\d.]+), (.+)", r.claim)
            ar, lam = map(float, match.group(1,2))
            found = summary[(summary.experiment == "main") & (summary.method == match.group(3))
                & np.isclose(summary.alert_rate,ar) & np.isclose(summary["lambda"],lam)] if not summary.empty else pd.DataFrame()
            half = float(found.iloc[0].cost_per100_ci95_half) if len(found)==1 else np.nan
            old_half = float(r.manuscript_ci95_half)
            rows.append({"Manuscript claim": r.claim + " (95% CI half-width)", "Existing value": old_half,
                "Generated BAF value": half, "Difference": half-old_half,
                "Supported?": "Compare stated CI method; original method unspecified" if np.isfinite(half) else "UNSUPPORTED: pending",
                "Source artifact": str(out / "processed/summary.csv")})
    if not summary.empty:
        main = summary[summary.experiment == "main"]
        wins, increases = [], []
        for _, g in main.groupby(["alert_rate", "lambda"]):
            ref = g[g.method=="DeCCaF"]
            if len(ref)==1:
                wins.append(bool(ref.iloc[0].cost_per100_mean <= g.cost_per100_mean.min()))
                fd = g[g.method.str.startswith("FairDefer")]
                if ref.iloc[0].cost_per100_mean != 0:
                    increases.extend((fd.cost_per100_mean/ref.iloc[0].cost_per100_mean-1).tolist())
        rows.append({"Manuscript claim": "DeCCaF gives the lowest cost in every setting", "Existing value": "every setting",
            "Generated BAF value": f"{sum(wins)}/{len(wins)} regimes (point means; ties included)",
            "Difference": "not a significance test", "Supported?": "YES (point means)" if len(wins)==6 and all(wins) else "NO / incomplete",
            "Source artifact": str(out / "processed/summary.csv")})
        if increases:
            rows.append({"Manuscript claim": "only a modest cost increase", "Existing value": "modest",
                "Generated BAF value": f"relative mean cost change vs DeCCaF range {min(increases):.6g} to {max(increases):.6g}",
                "Difference": "No prespecified numerical definition of modest", "Supported?": "QUALITATIVE CLAIM NOT CERTIFIED",
                "Source artifact": str(out / "processed/summary.csv")})
    if not pairs.empty:
        for (method, baseline), g in pairs[pairs.baseline.isin(["OvA", "DeCCaF"])].groupby(["method","baseline"]):
            rows.append({"Manuscript claim": f"{method} wins in most settings vs {baseline}", "Existing value": "most settings",
                "Generated BAF value": f"{int((g.win_rate>0.5).sum())}/{len(g)} regimes have paired win rate >0.5",
                "Difference": "Strict wins, ties not wins; not a population claim", "Supported?": "YES (descriptive)" if len(g)==6 and (g.win_rate>0.5).sum()>3 else "NO / incomplete",
                "Source artifact": str(out / "audit/paired_comparisons.csv")})
    corr = read_csv(out / "processed/eo_reliability.csv")
    if (out / "audit/prediction_validation/manifest.json").exists():
        from eo_reconciliation import reliability_claim
        rows.append(reliability_claim(out))
    else:
        rows.append({"Manuscript claim": "expected EO closely tracks realised EO", "Existing value": "closely tracks",
            "Generated BAF value": "Pending" if corr.empty else f"Pearson range {corr.pearson.min():.6g} to {corr.pearson.max():.6g}; Spearman {corr.spearman.min():.6g} to {corr.spearman.max():.6g}",
            "Difference": "Descriptive correlations; no prespecified closeness criterion", "Supported?": "NOT CERTIFIED",
            "Source artifact": str(out / "processed/eo_reliability.csv")})
    snapshot = out / "audit/manuscript_before_results.tex"
    if snapshot.exists():
        text = snapshot.read_text()
        table = re.search(r"\\label\{tab:main_costs_merged\}(.*?)\\end\{table\*\}",text,re.S)
        if table:
            for line in table.group(1).split(r"\\"):
                match = re.search(r"(0\.\d+)\s*&\s*(0\.\d+)\s*&(.+)",line,re.S)
                if not match:
                    continue
                ar, lam = map(float,match.group(1,2))
                old = float(re.findall(r"\d+\.\d+",match.group(3).split("&")[-1])[0])
                found = pairs[(pairs.method=="FairDefer-0.05") & (pairs.baseline=="OvA")
                    & np.isclose(pairs.alert_rate,ar) & np.isclose(pairs["lambda"],lam)] if not pairs.empty else pd.DataFrame()
                actual = float(found.iloc[0].win_rate) if len(found)==1 else np.nan
                rows.append({"Manuscript claim": f"Paired win fraction vs OvA, ar={ar}, lambda={lam}",
                    "Existing value": old, "Generated BAF value": actual, "Difference": actual-old,
                    "Supported?": "MATCH_AT_PRINTED_PRECISION" if np.isfinite(actual) and round(actual,2)==old else "DISCREPANCY / pending",
                    "Source artifact": str(out / "audit/paired_comparisons.csv")})
        runtime = read_csv(out / "processed/runtime.csv")
        table = re.search(r"\\label\{tab:runtime_scaling\}(.*?)\\end\{table\}",text,re.S)
        if table:
            for line in table.group(1).split(r"\\"):
                match = re.search(r"N_b\{=\}(\d+)\$(.+)",line,re.S)
                if not match:
                    continue
                size = int(match.group(1))
                for team, cell in zip((5,10,25,50),match.group(2).split("&")[1:]):
                    nums = re.findall(r"\d+(?:\.\d+)?",cell)
                    found = runtime[(runtime.batch_size==size)&(runtime.experts==team)] if not runtime.empty else pd.DataFrame()
                    for metric, literal in zip(("runtime_median","runtime_p95","gap_median"),nums):
                        old = float(literal) / (100 if metric=="gap_median" else 1)
                        actual = float(found.iloc[0][metric]) if len(found)==1 else np.nan
                        rows.append({"Manuscript claim": f"Runtime N={size}, J={team}, {metric}", "Existing value": old,
                            "Generated BAF value": actual, "Difference": actual-old,
                            "Supported?": "Measured comparison; original runtime hardware and gap aggregation unspecified" if np.isfinite(actual) else "UNSUPPORTED: pending",
                            "Source artifact": str(out / "processed/runtime.csv")})
        # Explicitly retain literal values of every unmapped secondary-table
        # entry instead of pretending to know its missing operating regime.
        for label in ("cost_fairness_tradeoff","group_def","eo_reliability_short","ablation"):
            table = re.search(r"\\label\{tab:"+label+r"\}(.*?)\\end\{table\*?\}",text,re.S)
            if table:
                for line in table.group(1).splitlines():
                    if "&" not in line:
                        continue
                    for number in re.findall(r"(?<![\w])\d+\.\d+",line):
                        rows.append({"Manuscript claim": f"tab:{label}: {line.strip()}", "Existing value": number,
                            "Generated BAF value": "Not uniquely scenario-mapped", "Difference": "Not identifiable",
                            "Supported?": "UNSUPPORTED AS WRITTEN", "Source artifact": str(snapshot)})
    for claim, source in (("Secondary trade-off/group/ablation numeric claims", "summary.csv"),
                          ("Existing calibration claims", "calibration_summary.csv")):
        rows.append({"Manuscript claim": claim, "Existing value": "See immutable manuscript snapshot and all_numeric_tokens.csv",
            "Generated BAF value": str(out / "processed" / source), "Difference": "Original complete scenario/aggregation not uniquely specified",
            "Supported?": "UNSUPPORTED AS WRITTEN; generated values must identify their exact scenario",
            "Source artifact": str(out / "processed" / source)})
    if snapshot.exists():
        # Paragraph-level inventory covers qualitative assertions and empirical
        # numbers in prose as well as the cell-level comparisons above.
        text=snapshot.read_text()
        for match in re.finditer(r"(?:^|\n)(As per Table[^\n]+|Table~\\ref\{tab:[^\n]+|We evaluate the end-to-end[^\n]+|To summarize the trade-off[^\n]+)",text):
            context=match.group(1)
            rows.append({"Manuscript claim":context,"Existing value":"; ".join(re.findall(r"\d+(?:\.\d+)?",context)) or "qualitative",
                "Generated BAF value":"See scenario-specific numerical comparisons and generated tables",
                "Difference":"Qualitative interpretation is not numerically identifiable without a prespecified criterion",
                "Supported?":"NOT CERTIFIED AS WRITTEN; replace with evidence-bounded description",
                "Source artifact":str(snapshot)})
        for pattern in (r"Experiments on the BAF fraud dataset.*?expected cost\.",
                        r"On BAF under temporal drift with simulated experts,.*?runtimes\."):
            for match in re.finditer(pattern,text):
                rows.append({"Manuscript claim":match.group(),"Existing value":"qualitative performance assertion",
                    "Generated BAF value":"summary.csv; eo_reliability.csv; runtime.csv",
                    "Difference":"No prespecified meaning of modest, substantial or practical",
                    "Supported?":"NOT CERTIFIED AS WRITTEN; replace with measured evidence",
                    "Source artifact":str(out/"processed")})
    frame = pd.DataFrame(rows).rename(columns={"Existing value":"Existing manuscript value", "Source artifact":"Artifact"})
    if summary.empty or not summary.publication_complete.all():
        provisional=frame["Supported?"].str.startswith(("YES","MATCH","NO /","DISCREPANCY"),na=False)
        frame.loc[provisional,"Supported?"]="INSUFFICIENT EVIDENCE: incomplete confirmatory study; provisional numerical comparison only"
    frame.to_csv(out / "audit/manuscript_comparison.csv", index=False)
    (out / "audit/manuscript_comparison.md").write_text("# Manuscript claims versus generated BAF evidence\n\n" + md_table(frame) + "\n")
    normalized=[]
    original_lines=snapshot.read_text().splitlines() if snapshot.exists() else []
    complete=not summary.empty and bool(summary.publication_complete.all())
    for _,r in frame.iterrows():
        raw=str(r["Supported?"])
        status="INSUFFICIENT EVIDENCE"
        if summary.empty or "pending" in raw.lower() or "no generated" in raw.lower():
            status="NOT EVALUATED"
        elif complete:
            if raw.startswith("MATCH"):
                status="SUPPORTED"
            elif raw.startswith("YES") or raw.startswith("Compare stated CI"):
                status="SUPPORTED WITH REVISION"
            elif raw.startswith(("DISCREPANCY","NO /","CONTRADICTED")):
                status="CONTRADICTED"
        claim=str(r["Manuscript claim"])
        search=claim
        if claim.startswith(("main cost:","Paired win")):
            search=r"\label{tab:main_costs_merged}"
        elif claim.startswith("Runtime N="):
            search=r"\label{tab:runtime_scaling}"
        elif claim.startswith("tab:"):
            search=claim.split(":",2)[-1].strip()
        line=next((i for i,text in enumerate(original_lines,1) if search in text),None)
        normalized.append({"Location":str(snapshot)+(":"+str(line) if line else " (see claim inventory)"),
            "Manuscript claim/value":claim+" | "+str(r["Existing manuscript value"]),
            "Generated evidence":r["Generated BAF value"],"Difference":r["Difference"],"Status":status,"Artifact":r["Artifact"]})
    normalized=pd.DataFrame(normalized)
    normalized.to_csv(out/"audit/claim_audit.csv",index=False)
    (out/"audit/claim_audit.md").write_text("# Claim audit\n\nStatuses compare saved evidence, not significance tests. Any incomplete study remains provisional; publication additionally requires the post-experiment tests.\n\n"+md_table(normalized)+"\n")
    return frame


def write_verification_report(out, verification):
    out = Path(out)
    snapshot = out / "audit/manuscript_before_results.tex"
    if snapshot.exists():
        # Inventories/comparisons only; no win rate calculation or paper edits.
        audit_manuscript(snapshot, out)
    summary = read_csv(out / "processed/summary.csv")
    trials = read_csv(out / "processed/trials.csv")
    pairs = verified_comparisons(trials, verification) if not trials.empty and verification["inputs_verified"] else pd.DataFrame()
    pairs.to_csv(out / "audit/paired_comparisons.csv", index=False)
    # Retain the two quantities side by side, in auditable natural units.
    if not trials.empty:
        quantities = trials.copy()
        quantities["expected_cost_per100"] = 100*quantities.expected_assignment_cost/quantities.n
        quantities.to_csv(out / "audit/expected_and_realised_trials.csv",index=False)
    comparison = claim_comparison(out, summary, pairs)
    manifest=json.loads((out/"manifest.json").read_text())
    if verification.get("all_scenarios_accounted_for", False):
        from lock_evaluation_results import seal_results, sealed_result_issues
        main_issues = sealed_result_issues(out, "main")
        if main_issues:
            raise ValueError("Accepted main seal failed verification: " + "; ".join(main_issues))
        seal_results(out, "all")
    solver_rows,solver_counts=solver_inventory(out,manifest["config"]["solver"]["time_limit"])
    solver_rows.to_csv(out/"audit/solver_inventory.csv",index=False)
    json_write(out/"audit/scenario_outcomes.json",{
        **{k:verification[k] for k in ("expected_scenarios","observed_scenarios","complete_scenarios","failed_scenarios")},
        "missing_scenarios":len(verification["missing_scenarios"]), **solver_counts,
        "skipped_definition":"No scenario-exclusion or intentional-skip rule exists; absent artifacts are MISSING, not assumed skipped",
        "timeout_definition":"FEASIBLE/UNKNOWN with recorded solver wall time >= configured limit; exact termination reason is not saved by the frozen router"})
    from supplemental_audits import slack_summary,paired_tradeoffs
    slack=slack_summary(solver_rows) if not solver_rows.empty else pd.DataFrame()
    slack.to_csv(out/"audit/slack_utilization.csv",index=False)
    if not trials.empty and verification["inputs_verified"]:
        contrasts,tradeoffs=paired_tradeoffs(trials,True,manifest["config"]["trials"])
        contrasts.to_csv(out/"audit/paired_tradeoff_trials.csv",index=False)
        tradeoffs.to_csv(out/"audit/paired_tradeoff_summary.csv",index=False)
    coverage_status = ("COMPLETE, input audit passed." if verification["study_complete"] else
        "ALL SCENARIOS ACCOUNTED FOR, with unavailable trial metrics. Publication/comparison gates remain blocked."
        if verification.get("all_scenarios_accounted_for", False) else
        "INCOMPLETE — not eligible for empirical manuscript replacement.")
    lines = ["# BAF verification report", "", "Status: " + coverage_status,
        "", "## 1. Scenario coverage", "", f"Expected {verification['expected_scenarios']}; observed {verification['observed_scenarios']}; complete {verification['complete_scenarios']}; failed {verification['failed_scenarios']}; missing {len(verification['missing_scenarios'])}.",
        "Full missing identities, input mismatches and statuses: `pairing_verification.json`. Missing is not counted as successful or as an observed solver failure. No deliberate scenario skips are permitted (skipped=0). Missing scenarios remain missing, not silently classified as skipped.",
        f"Model-training scenarios required before test unlock: {len(planned_training(manifest['config']))}. Evaluation scenario counts denote individual trial-policy conditions, not training pipelines or individual solver batches.",
        "", "## 2. Solver infeasibilities and time limits", "", str(verification.get("solver_status_counts", {})),
        "Every attempt, including FEASIBLE (not proven optimal), UNKNOWN, INFEASIBLE and MODEL_INVALID, is retained in `solver_attempts.csv`. "
        "Time-limit flags compare recorded runtime to the limit; nonoptimal status alone cannot establish the precise termination cause.",
        "", "## 3–4. Test alerts and prevalence", "", "Frozen numerical threshold, not a quota. Validation-selection score quantile uses method='higher', and ties are included (score >= threshold). "
        "Requested ar is not assumed to be the achieved test rate. `test_alerts.csv` retains requested/realised rates, counts, threshold and prevalence for every trial/model regime."]
    alerts = read_csv(out / "audit/test_alerts.csv")
    if not alerts.empty:
        primary = alerts[alerts.experts==25]
        alert_summary = primary.groupby(["alert_rate","lambda"]).agg(
            trials=("trial","nunique"), requested_alert_rate=("requested_alert_rate","first"),
            realised_rate_mean=("realised_alert_rate","mean"), realised_rate_min=("realised_alert_rate","min"),
            realised_rate_max=("realised_alert_rate","max"), alerted_n_min=("alerted_test_n","min"),
            alerted_n_max=("alerted_test_n","max"), prevalence_mean=("alerted_fraud_prevalence","mean")).reset_index()
        lines += ["", md_table(alert_summary)]
    else:
        lines += ["", "Pending final evaluation; no held-out prevalence has been calculated by this report."]
    lines += ["", "## 5. Main 25-trial results", ""]
    if not summary.empty:
        main = summary[summary.experiment=="main"]
        cols = ["alert_rate","lambda","method","trials_complete","cost_per100_mean","cost_per100_ci95_half",
                "delta_eo_mean","delta_def_mean","delta_cost_mean","delta_conc_mean","expected_eo_mean","realised_eo_mean"]
        lines += [md_table(main[[c for c in cols if c in main]])]
    else:
        lines += ["Pending; no numerical BAF main result is available."]
    if not trials.empty:
        main_trials=trials[trials.experiment=="main"].sort_values(["alert_rate","lambda","method","trial"])
        main_trials.to_csv(out/"audit/main_trial_values.csv",index=False)
        lines += ["", "All 25 individual values for every main condition are retained in [main_trial_values.csv](main_trial_values.csv), with seeds, scenario identity, completion flags, realised costs/disparities and expected quantities. No trial is replaced by an aggregate or silently omitted."]
        # A compact report appendix still displays every trial, not just a link.
        trial_display=main_trials[[c for c in ("alert_rate","lambda","method","trial","seed","complete","cost_per100","delta_eo","delta_def","delta_cost","delta_conc","expected_assignment_cost","expected_eo","realised_eo") if c in main_trials]]
    else:
        trial_display=pd.DataFrame()
    lines += ["", "## 6. Paired comparisons", "", "Pairing is checked from shared frozen bundles, saved expert observations, deterministic case order, groups, seeds and per-batch capacities before win rates. "
        "WorkerRates intentionally substitutes constant error estimates; FR changes the automated decision rule. Neither obtains additional observations. Identical toy assignments are only a software test.", "", md_table(pairs[pairs.baseline.isin(["DeCCaF","OvA"])] if not pairs.empty else pairs)]
    for heading, filename in (("7. EO reliability", "eo_reliability.csv"), ("8. Group calibration", "calibration_summary.csv"),
                              ("13. Measured scalability", "runtime.csv")):
        lines += ["", "## " + heading, "", md_table(read_csv(out / "processed" / filename))]
    for heading, experiment in (("9. Ablations", "ablation"), ("10. Group-definition sensitivity", "groups"), ("11. Capacity sensitivity", "capacities")):
        frame = summary[summary.experiment==experiment] if not summary.empty else pd.DataFrame()
        cols = ["alert_rate","lambda","grouping","capacity_regime","method",
                "trials_required","trials_observed","trials_complete","publication_complete",
                "cost_per100_n","cost_per100_missing_n","cost_per100_mean","cost_per100_ci95_half",
                "delta_eo_n","delta_eo_mean","delta_def_n","delta_def_mean",
                "delta_cost_n","delta_cost_mean","delta_conc_n","delta_conc_mean"]
        lines += ["", "## " + heading, "", md_table(frame[[c for c in cols if c in frame]] if not frame.empty else frame)]
        lines += ["Available metric counts (`*_n`) are shown against the unchanged planned denominator (`trials_required`). "
                  "A failed required batch makes full-trial metrics unavailable; no partial-trial imputation is used. "
                  "For example, n=24 is an available-case descriptive estimate, not a completed 25-trial comparison. "
                  "Unequal-coverage aggregates must not be treated as identically covered paired comparisons."]
    pareto = read_csv(out / "processed/pareto.csv")
    lines += ["", "## 12. Pareto analysis", "", "All grid points and paired contrasts: `../processed/pareto.csv`. The following are nondominated mean contrasts; no test-selected configuration is deployed.", "",
              md_table(pareto[pareto.pareto_efficient] if not pareto.empty else pareto),
              "", "## 14. Confidence intervals and trial variation", "", CI,
              "", "Purpose-derived trial seeds vary LightGBM/Optuna, month-6 selection/calibration split, synthetic expert characteristics and keyed decisions, restricted expert observations, batch permutation, capacity realization, random routing, solver search and synthetic grouping. "
              "BAF rows, temporal roles, age cutoff, cost ratios, fairness grid and seed derivation are fixed. Solver wall-clock limits can add hardware-dependent incumbent variation. Exact seeds and fitted parameters are in each model's parameters.json and the run manifest.",
              "", "## 15. Contradictions and unsupported claims", "", md_table(comparison),
              "", "## Expected versus realised quantities", "", "Raw assignments retain p_hat, estimated_fn/fp and expected_cost. Batch/trial CSVs retain expected_assignment_cost separately from realised cost_per100, expected_eo separately from realised_eo/delta_eo, and realised delta_cost. "
              "CP-SAT objective includes scaled rounding and possible slack penalties and is not realised cost. Replay checks recompute actual decisions/cost and expected cost separately. Side-by-side values are in expected_and_realised_trials.csv. Reliability compares the same expected-mass-eligible groups; undefined gaps/correlations stay NA.",
              "", "## Reproduction and publication gate", "", "Configuration, data, frozen model and input hashes: manifest.json, frozen.json and input_evidence_sha256.json. "
              "Verifier/scripts/test hashes are saved separately. Publication requires complete exact scenario coverage, verified pair inputs, this comparison, and the full test suite run after all experimental stages. Missing IJCAI assets/toolchain remain a separate compilation blocker."]
    for filename in ("month_statistics.csv", "split_statistics.csv"):
        lines += ["", "### " + filename, "", md_table(read_csv(out / "processed" / filename))]
    lines += ["", "## Solver outcome and slack inventory", "", md_table(pd.DataFrame([solver_counts])),
        "Counts are reported both by batch and by scenario; categories overlap. A feasible nonoptimal scenario is not discarded. Full logs, including partial scenarios without trial.csv, are in [solver_inventory.csv](solver_inventory.csv). "
        "UNKNOWN without an incumbent means no feasible solution was returned; it does not prove INFEASIBLE. "
        "MODEL_INVALID is a model-validation status, separately counted. Missing artifacts and audit errors are not automatically classified as implementation failures; those require recorded exception/log evidence. "
        "Continuous violations are measured against the configured expected constraints, not against realised EO. The frozen solver does not store an explicit termination-cause enum: runtime-at-limit counts are an operational classification, and unresolved termination reasons are shown separately rather than hidden.",
        "", "## Temporal provenance and immutable hashes", "",
        "Upstream model/encoder: months 0–3. Downstream automatic/HEM encoders/models: months 4–5. Tuning, calibration and alert-threshold selection: month 6 only. Fairness configurations were declared before evaluation. Test: month 7 only.",
        "The verifier checks model encoder fit IDs, expert-observation months, saved fit provenance, global freeze and evaluation receipts, and reproduces thresholds from month-6 scores. "
        + ("These artifact checks passed; the inspected execution path does not use month 7 for fitting or selection." if verification["study_complete"] else "Final no-leakage certification is pending completion of the frozen pipeline and artifact checks."),
        "This is a code/artifact audit, not an operating-system-level attestation of every possible data access.",
        f"Manifest SHA256: `{digest(out/'manifest.json')}`. BAF SHA256: `{manifest['data_sha256']}`.",
        "Frozen pipeline SHA256: `"+(digest(out/"frozen.json") if (out/"frozen.json").exists() else "PENDING")+"`. All model, observation, source, input and raw-output hashes are enumerated in input_evidence_sha256.json; scripts/tests are hashed in baf_verification_certificate.json.",
        "", "## Appendix: every main trial", "", md_table(trial_display)]
    lines += ["", "## Detailed scientific audit supplements", "",
        "- [Model scenario inventory](model_scenario_inventory.csv): all planned model IDs, seeds, preprocessing/config/artifact hashes and status. Per-model runtimes and warning streams were not instrumented and are explicitly unavailable, not estimated from timestamps.",
        "- [Leakage audit](leakage_audit.json): retrospective artifact checks against the existing freeze. Raw label-domain validation occurred at loading; the Python role lock is not an OS-level access barrier. A comprehensive separately saved pre-unlock audit was not produced.",
        "- [Baseline integrity](baseline_integrity.json): exact pointwise replay, frozen global solver provenance and intended WorkerRates information restriction.",
        "- [EO batch eligibility](eo_batch_eligibility.csv): every evaluated batch and explicit exclusion reason. Correlation CIs were not predefined and are not added post hoc. Repeated cases across trials make correlations descriptive.",
        "- [Slack utilisation](slack_utilization.csv): per-constraint fraction, mean, median and maximum, including zeros in feasible batches; infeasible batches are counted separately.",
        "- [Capacity workloads](capacity_workloads.csv): actual per-worker loads, capacities and utilization for the complete capacity sensitivity.",
        "- [Paired trade-off trials](paired_tradeoff_trials.csv) and [summary](paired_tradeoff_summary.csv): absolute/relative cost and each fairness difference. Incomplete pairs are retained and do not yield a confirmatory mean/CI on a favourable subset.",
        "- [Month-by-age description](month_age_distributions.csv): descriptive temporal prevalence/group-composition shifts only, generated after final test unlock.",
        "- [Main result seal](main_results_manifest.json) and [full result seal](all_results_manifest.json): write-once scenario/trial inventories with exact raw metrics, fairness configuration, solver logs and raw-artifact SHA256 checksums. Each has a separate .sha256 checksum; this is application-level immutability, not WORM storage.",
        "No additional alert-recall or correlation-CI analysis was inserted: these were not part of the predefined reporting implementation. Supplemental diagnostics do not alter the confirmatory experiment."]
    lines += ["", "The location-indexed claim audit with SUPPORTED / SUPPORTED WITH REVISION / CONTRADICTED / NOT EVALUATED / INSUFFICIENT EVIDENCE statuses is [claim_audit.md](claim_audit.md). No incomplete paired comparison certifies a claim."]
    eo_contract = out / "audit/eo_reconciliation.md"
    if eo_contract.exists():
        lines += ["", "## Distinguishing realised-EO reduction from proxy reliability", "", eo_contract.read_text()]
    path = out / "audit/BAF_verification_report.md"
    path.write_text("\n".join(lines) + "\n")
    cert = {"study_complete": verification["study_complete"], "inputs_verified": verification["inputs_verified"],
            "all_scenarios_accounted_for": verification.get("all_scenarios_accounted_for", False),
            "files": {str(p): digest(p) for p in [path, out / "audit/manuscript_comparison.csv",
                       out / "audit/manuscript_comparison.md", out / "audit/pairing_verification.json",
                       out / "audit/input_evidence_sha256.json"] if p.exists()},
            "scripts_sha256": {str(p): digest(p) for p in sorted(Path("scripts").glob("*.py"))},
            "tests_sha256": {str(p): digest(p) for p in sorted(Path("tests").glob("*.py"))}}
    for p in sorted((out / "processed").glob("*.csv")):
        cert["files"][str(p)] = digest(p)
    for filename in ("paired_comparisons.csv", "paired_input_fingerprints.csv", "test_alerts.csv",
                     "solver_attempts.csv", "expected_and_realised_trials.csv", "main_claims.csv",
                     "all_numeric_tokens.csv", "manuscript_before_results.tex", "main_trial_values.csv",
                     "solver_inventory.csv", "scenario_outcomes.json","model_scenario_inventory.csv","leakage_audit.json",
                     "baseline_integrity.json","eo_batch_eligibility.csv","capacity_workloads.csv","slack_utilization.csv",
                     "paired_tradeoff_trials.csv","paired_tradeoff_summary.csv","month_age_distributions.csv",
                     "claim_audit.csv","claim_audit.md", "main_results_manifest.json", "main_results_manifest.sha256",
                     "eo_reconciliation.md", "eo_reconciliation.json",
                     "all_results_manifest.json", "all_results_manifest.sha256", "main_stage_certificate.json",
                     "main_results_verification.md", "main_manuscript_claim_audit.md", "main_manuscript_claim_audit.csv",
                     "main_results_provenance.json", "main_results_provenance.sha256", "main_evaluation_tests.xml"):
        p = out / "audit" / filename
        if p.exists():
            cert["files"][str(p)] = digest(p)
    for p in sorted((out / "audit/full_training").glob("*")):
        if p.is_file():
            cert["files"][str(p)] = digest(p)
    for p in sorted((out / "audit/observed_failures").rglob("*")):
        if p.is_file():
            cert["files"][str(p)] = digest(p)
    json_write(out / "audit/baf_verification_certificate.json", cert)
    return path


def publication_issues(out):
    """Fail closed: incomplete or stale evidence cannot authorize replacement."""
    out = Path(out)
    path = out / "audit/baf_verification_certificate.json"
    if not path.exists():
        return ["Missing BAF verification report/comparison certificate"]
    cert = json.loads(path.read_text())
    issues = []
    # The raw-result seal alone does not protect derived tables/figures/reports.
    # This later-stage publication gate never regenerates the accepted main seal.
    from full_study_seal import full_study_issues
    issues.extend(full_study_issues(out))
    if not cert["study_complete"] or not cert["inputs_verified"]:
        issues.append("BAF verification is incomplete or input checks failed")
    from lock_evaluation_results import sealed_result_issues
    for scope in ("main", "all"):
        issues.extend(sealed_result_issues(out, scope))
    main_certificate = out / "audit/main_stage_certificate.json"
    if not main_certificate.exists():
        issues.append("Missing completed main-stage verification certificate")
    else:
        main_record = json.loads(main_certificate.read_text())
        if not main_record.get("main_stage_verified"):
            issues.append("Main-stage verification did not pass")
        for name, sha in main_record.get("files", {}).items():
            if not Path(name).exists() or digest(name) != sha:
                issues.append("Main-stage evidence changed: " + name)
    for section in ("files", "scripts_sha256", "tests_sha256"):
        for name, sha in cert[section].items():
            if not Path(name).exists() or digest(name) != sha:
                issues.append("Verification evidence changed: " + name)
    evidence_path = out / "audit/input_evidence_sha256.json"
    if evidence_path.exists():
        for name, sha in json.loads(evidence_path.read_text()).items():
            if not Path(name).exists() or digest(name) != sha:
                issues.append("Experimental input/output changed after verification: " + name)
    state = json.loads((out / "study_status.json").read_text()) if (out / "study_status.json").exists() else {}
    stages = {r["stage"]: r for r in state.get("stages", [])}
    if any(stages.get(phase, {}).get("returncode") != 0 for phase in PHASES):
        issues.append("Not all six real experimental stages completed successfully")
    for phase in ("artifacts_and_audit", "artifact_verification"):
        if stages.get(phase, {}).get("returncode") != 0:
            issues.append("Missing successful post-experiment stage: " + phase)
    sequence = [r["stage"] for r in state.get("stages", [])]
    required_order = [*PHASES, "artifacts_and_audit", "artifact_verification", "tests"]
    if [name for name in sequence if name in required_order] != required_order:
        issues.append("Study/test stages are incomplete or out of preregistered order")
    tests = out / "audit/tests.xml"
    if not tests.exists() or stages.get("tests", {}).get("returncode") != 0:
        issues.append("Missing successful post-experiment full test run")
    else:
        suites = list(ET.parse(tests).getroot().iter("testsuite"))
        if not suites or sum(int(s.get("tests",0)) for s in suites)==0 or any(int(s.get("failures",0))+int(s.get("errors",0)) for s in suites):
            issues.append("Post-experiment test report is empty or has failures")
        if tests.stat().st_mtime < path.stat().st_mtime:
            issues.append("Tests predate the BAF verification certificate")
    return issues


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    args = parser.parse_args()
    verified = verify_inputs(args.results)
    print(write_verification_report(args.results, verified))
    raise SystemExit(0 if verified["study_complete"] else 1)
