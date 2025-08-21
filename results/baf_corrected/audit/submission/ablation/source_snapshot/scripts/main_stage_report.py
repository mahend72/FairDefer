"""Audit sealed main evidence only; never fit, reroute or update the manuscript."""
import argparse
from datetime import datetime, timezone
from itertools import product
import json
from pathlib import Path
import subprocess
import time
import traceback
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

from baf_verification import (CI, verify_inputs, verified_comparisons, solver_inventory,
                              claim_comparison, md_table, read_csv)
from fairdefer.experiments import methods_for, scenario_key
from fairdefer.reporting import KEYS, aggregate_trials, audit_manuscript
from fairdefer.utils import digest, json_write
from lock_evaluation_results import sealed_result_issues, write_once
from supplemental_audits import paired_tradeoffs, slack_summary


def test_counts(path):
    suites = list(ET.parse(path).getroot().iter("testsuite"))
    counts = {k:sum(int(s.get(k, 0)) for s in suites) for k in ("tests", "failures", "errors", "skipped")}
    counts["passed"] = counts["tests"]-counts["failures"]-counts["errors"]-counts["skipped"]
    counts["valid"] = counts["tests"] > 0 and counts["failures"] == counts["errors"] == 0
    return counts


def completeness(cfg, seal):
    rows = []
    observed = {}
    for record in seal["scenarios"]:
        observed.setdefault(record["scenario_id"], []).append(record)
    for ar, lam, trial, (method, _) in product(cfg["alert_rates"], cfg["lambdas"],
            range(cfg["trials"]), list(methods_for(cfg, "main"))):
        key = f"{scenario_key(trial, ar, lam, cfg['experts'])}_age_balanced_n{cfg['batch_size']}_{method.replace(' ', '-')}"
        found = observed.get(key, [])
        rows.append({"scenario_id":key, "alert_rate":ar, "lambda":lam, "trial":trial,
            "method":method, "records":len(found), "missing":not found,
            "complete":len(found) == 1 and found[0]["complete"],
            "state":"MISSING" if not found else "DUPLICATE" if len(found)>1 else
                    "COMPLETED" if found[0]["complete"] else "FAILED_WITH_RECORDED_SOLVER_STATUS"})
    matrix = pd.DataFrame(rows)
    expected = set(matrix.scenario_id)
    return matrix, {"planned":len(matrix), "actual":len(seal["scenarios"]),
        "completed":int(matrix.complete.sum()), "failed":int(matrix.state.eq("FAILED_WITH_RECORDED_SOLVER_STATUS").sum()),
        "duplicates":int((matrix.records-1).clip(lower=0).sum()), "missing":int(matrix.missing.sum()),
        "unexpected":sorted(set(observed)-expected), "missing_keys":matrix.loc[matrix.missing,"scenario_id"].tolist()}


def solver_summary(inventory):
    solves = inventory[inventory.solver_status != "NOT_APPLICABLE"]
    gaps = solves.optimality_gap.dropna()
    return {"routing_solves":len(solves), "non_solver_baseline_batches":len(inventory)-len(solves),
        "optimal":int(solves.solver_status.eq("OPTIMAL").sum()),
        "feasible_not_proven_optimal":int(solves.solver_status.eq("FEASIBLE").sum()),
        "infeasible":int(solves.infeasible.sum()), "failed_no_incumbent":int((~solves.feasible).sum()),
        "timeouts_by_runtime_rule":int(solves.timeout_by_runtime_rule.sum()),
        "termination_reason_unknown":int(solves.termination_reason_unknown.sum()),
        "runtime_median":float(solves.runtime_seconds.median()) if len(solves) else None,
        "runtime_p95":float(solves.runtime_seconds.quantile(.95)) if len(solves) else None,
        "gap_observed":len(gaps), "gap_missing":len(solves)-len(gaps),
        "gap_median":float(gaps.median()) if len(gaps) else None,
        "gap_p95":float(gaps.quantile(.95)) if len(gaps) else None,
        "gap_max":float(gaps.max()) if len(gaps) else None}


def condition_slack(inventory, trials):
    frame = inventory.merge(trials[["scenario", "alert_rate", "lambda", "method", "epsilon_eo", "epsilon_def", "epsilon_cost"]],
                            on="scenario", validate="many_to_one")
    frame = frame[frame.method.str.startswith("FairDefer")]
    rows = []
    for key, group in frame.groupby(["alert_rate", "lambda", "method"]):
        feasible = group[group.feasible]
        maps = [json.loads(s) for s in feasible.slack_values]
        for kind, tolerance in (("eo","epsilon_eo"), ("def","epsilon_def"), ("cost","epsilon_cost")):
            enabled = bool(group[tolerance].notna().any())
            values = np.array([sum(v for k,v in mapping.items() if k.startswith(kind+":")) for mapping in maps])
            used = int((values>0).sum())
            rows.append(dict(zip(["alert_rate", "lambda", "method"], key)) | {
                "constraint_type":kind, "enabled":enabled, "nominal_tolerance":group[tolerance].iloc[0],
                "batches":len(group), "feasible_batches":len(feasible), "failed_batches":int((~group.feasible).sum()),
                "applicable_batches":sum(any(k.startswith(kind+":") for k in m) for m in maps),
                "batches_using_slack":used, "percent_feasible_using_slack":100*used/len(values) if len(values) and enabled else np.nan,
                "mean_slack":float(values.mean()) if len(values) and enabled else np.nan,
                "median_slack":float(np.median(values)) if len(values) and enabled else np.nan,
                "max_slack":float(values.max()) if len(values) and enabled else np.nan})
    return pd.DataFrame(rows)


def provenance(out, seal):
    """Append a linked write-once attestation; never amend the existing seal."""
    path = out / "audit/main_results_provenance.json"
    if path.exists():
        record = json.loads(path.read_text())
        if record["main_manifest_sha256"] != digest(out / "audit/main_results_manifest.json"):
            raise ValueError("Main provenance refers to a different seal")
        if digest(path) != path.with_suffix(".sha256").read_text().strip():
            raise ValueError("Main provenance checksum mismatch")
        return record
    manifest = json.loads((out / "manifest.json").read_text())
    frozen = json.loads((out / "frozen.json").read_text())
    cfg = manifest["config"]
    state = json.loads((out / "study_status.json").read_text())
    config_path = Path(state["config"])
    import yaml
    if yaml.safe_load(config_path.read_text()) != cfg:
        raise ValueError("Current configuration differs from frozen configuration")
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True)
    models, references = {}, {}
    for row in seal["scenarios"]:
        key = scenario_key(row["trial_id"], row["alert_rate"], row["lambda"], cfg["experts"])
        references[row["scenario_id"]] = key
        models[key] = {f"models/{key}/{name}":frozen["files"][f"models/{key}/{name}"]
                       for name in ("fitted.joblib", "parameters.json")}
    record = {"attested_utc":datetime.now(timezone.utc).isoformat(),
        "seal_file_mtime_utc":datetime.fromtimestamp((out/"audit/main_results_manifest.json").stat().st_mtime, timezone.utc).isoformat(),
        "timestamp_note":"Attestation time is current; seal timestamp is filesystem metadata, not an independently witnessed timestamp.",
        "main_manifest_sha256":digest(out / "audit/main_results_manifest.json"),
        "git_commit":git.stdout.strip() if git.returncode==0 else None,
        "git_unavailable_reason":git.stderr.strip() if git.returncode else None,
        "source_sha256":manifest["source_sha256"], "config_path":str(config_path),
        "config_file_sha256":digest(config_path), "configuration":cfg,
        "scenario_model_references":references, "model_artifact_sha256":models,
        "immutability":"Write-once application enforcement and checksums, not OS-level WORM storage; no main raw files are written by this audit."}
    content = (json.dumps(record, sort_keys=True, indent=2)+"\n").encode()
    write_once(path, content)
    write_once(path.with_suffix(".sha256"), (digest(path)+"\n").encode())
    return record


def generate(out):
    out = Path(out)
    issues = sealed_result_issues(out, "main")
    if issues:
        raise ValueError("Main-stage report blocked: "+"; ".join(issues))
    seal_path = out / "audit/main_results_manifest.json"
    seal = json.loads(seal_path.read_text())
    cfg = json.loads((out / "manifest.json").read_text())["config"]
    tests_path = out / "audit/main_evaluation_tests.xml"
    tests = test_counts(tests_path)
    if not tests["valid"] or tests_path.stat().st_mtime < seal_path.stat().st_mtime:
        raise ValueError("Missing successful post-seal main tests")
    stage = out / "audit/main_stage"
    (stage / "processed").mkdir(parents=True, exist_ok=True)
    (stage / "audit").mkdir(exist_ok=True)
    matrix, coverage = completeness(cfg, seal)
    matrix.to_csv(stage / "completeness_matrix.csv", index=False)
    json_write(stage / "completeness.json", coverage)
    if coverage["planned"]!=1200 or coverage["actual"]!=1200 or coverage["duplicates"] or coverage["missing"] or coverage["unexpected"]:
        raise ValueError("Main-stage completeness failed; see completeness.json")
    provenance(out, seal)
    verification = verify_inputs(out, phase="main", audit_dir=stage / "audit")
    if not verification["inputs_verified"]:
        raise ValueError("Main pairing/metric replay failed; paired comparisons blocked")
    trials = pd.concat([pd.read_csv(out / row["raw_result_artifact"]) for row in seal["scenarios"]], ignore_index=True)
    summary = aggregate_trials(trials, cfg["trials"])
    # Preserve failed-trial counts without publishing complete-case estimates.
    for column in summary:
        if column.endswith(("_mean", "_ci95_half")):
            summary.loc[~summary.publication_complete, column] = np.nan
    pd.testing.assert_frame_equal(aggregate_trials(trials, cfg["trials"]), aggregate_trials(trials, cfg["trials"]))
    trials.to_csv(stage / "processed/trials.csv", index=False)
    summary.to_csv(stage / "processed/summary.csv", index=False)
    pairs = verified_comparisons(trials, verification)
    for column in ("win_rate", "cost_difference_mean", "cost_difference_ci95_half"):
        pairs.loc[pairs.paired_trials != cfg["trials"], column] = np.nan
    pairs.to_csv(stage / "audit/paired_comparisons.csv", index=False)
    contrasts, tradeoffs = paired_tradeoffs(trials, True, cfg["trials"])
    contrasts.to_csv(stage / "paired_trial_differences.csv", index=False)
    tradeoffs.to_csv(stage / "paired_tradeoffs.csv", index=False)
    inventory, counts = solver_inventory(out, cfg["solver"]["time_limit"], phase="main")
    inventory.to_csv(stage / "solver_inventory.csv", index=False)
    solver = solver_summary(inventory)
    json_write(stage / "solver_summary.json", solver)
    slack_summary(inventory).to_csv(stage / "slack_by_trial_constraint.csv", index=False)
    slack = condition_slack(inventory, trials)
    slack.to_csv(stage / "slack_by_condition.csv", index=False)
    snapshot = stage / "audit/manuscript_before_results.tex"
    write_once(snapshot, Path("Fairdefer-manuscript.tex").read_bytes())
    audit_manuscript(snapshot, stage)
    claim_comparison(stage, summary, pairs)
    claims = read_csv(stage / "audit/claim_audit.csv")
    claims["Status"] = claims.Status.replace({"NOT EVALUATED":"NOT YET EVALUATED"})
    claims = claims.rename(columns={"Location":"Manuscript location", "Manuscript claim/value":"Existing claim/value", "Generated evidence":"Generated result"})
    # CI agreement is checked numerically, independently of its unspecified
    # historical construction; different values cannot be labelled supported.
    raw_claims = read_csv(stage / "audit/manuscript_comparison.csv")
    for i, row in raw_claims.iterrows():
        if "CI half-width" in str(row["Manuscript claim"]) and summary.publication_complete.all():
            old, new = float(row["Existing manuscript value"]), float(row["Generated BAF value"])
            claims.loc[i,"Status"] = "SUPPORTED WITH REVISION" if np.isfinite(new) and round(new,2)==old else "CONTRADICTED"
    for phrase in ("FairDefer stays very close to DeCCaF", "substantial fairness reduction"):
        claims.loc[len(claims)] = [str(snapshot), phrase, "See signed, scenario-specific paired_tradeoffs.csv; no predefined magnitude criterion", "Not numerically defined", "INSUFFICIENT EVIDENCE", str(stage / "paired_tradeoffs.csv")]
    claim_path = out / "audit/main_manuscript_claim_audit.md"
    claims.to_csv(claim_path.with_suffix(".csv"), index=False)
    claim_path.write_text("# Main-stage manuscript claim audit\n\nMain evidence only; no manuscript replacement is authorized. Secondary studies remain separate.\n\n"+md_table(claims)+"\n")
    alerts = read_csv(stage / "audit/test_alerts.csv")
    metric_columns = ["alert_rate","lambda","method","trials_complete"]
    metric_columns += [m+s for m in ("cost_per100","delta_eo","delta_def","delta_cost","delta_conc") for s in ("_mean","_ci95_half","_n")]
    tradeoff_columns = [c for c in tradeoffs if c in ("alert_rate","lambda","method","baseline","complete_pairs","comparison_valid") or c.endswith(("_mean","_ci95_half"))]
    lines = ["# Main-stage results verification", "", "Main-stage evidence only. This report does not authorize manuscript replacement or final paper-wide conclusions.",
        "", "## Completion", "", md_table(pd.DataFrame([coverage | counts])),
        "Counts overlap: a completed trial may contain a feasible timed-out solve. Missing and unexpected keys are listed in main_stage/completeness.json; all 1,200 identities are in completeness_matrix.csv.",
        "", "## Manifest", "", f"Write-once main manifest: `{seal_path}`; SHA256 `{digest(seal_path)}`.",
        "Linked timestamp/git/source/config/model references: main_results_provenance.json and its checksum. Hash verification is not filesystem write protection; no raw main files are written by this audit.",
        "", "## Post-main tests", "", md_table(pd.DataFrame([tests])),
        "", "## Alerting", "", "Frozen month-6 selection-score threshold, not a month-7 quota; score >= threshold includes ties. All trial/regime values follow.", md_table(alerts),
        "", "## Pairing integrity", "", f"Inputs verified: {verification['inputs_verified']}; paired groups: {verification['verified_pair_groups']}. Full signatures, model/expert-observation/bundle hashes and replay checks: main_stage/audit/pairing_verification.json and paired_input_fingerprints.csv.",
        "", "## Solver status", "", md_table(pd.DataFrame([solver])),
        "Timeout counts use FEASIBLE/UNKNOWN and runtime >= the frozen limit. Other nonoptimal termination reasons remain unknown. NOT_APPLICABLE baseline batches are not counted as routing solves; failures are not excluded from runtime distributions.",
        "", "## Slack usage", "", md_table(slack),
        "Slack statistics sum the variables of each constraint type within a batch. Feasible zero-slack batches remain in the denominator; failed and inapplicable batches are separately counted. Disabled cost parity is NA, not evidence of strict satisfaction. Realised disparities below are separate from nominal tolerances and optimisation slack.",
        "", "## Main utility and fairness results", "", md_table(summary[[c for c in metric_columns if c in summary]]),
        "Primary Cost/100 is realised cost per 100 alerts. Full-stream cost and expected_assignment_cost remain separately named in processed/trials.csv. Undefined metrics retain their finite-observation counts; failed comparisons do not receive complete-case confirmatory means.",
        "", "## FairDefer vs OvA", "", md_table(pairs[pairs.baseline=="OvA"]),
        "", "## FairDefer vs DeCCaF", "", md_table(pairs[pairs.baseline=="DeCCaF"]),
        "", "## Paired fairness–utility differences", "", md_table(tradeoffs[tradeoff_columns]),
        "Differences are FairDefer minus baseline; positive cost/disparity differences are increases. Raw paired differences, including failed/missing pairs, are retained. No global superiority interpretation is implied.",
        "", "## Observed anomalies and limitations", "", "All failures, nonoptimal solves, slack and undefined metrics remain in the linked inventories. Negative comparisons are retained. Unqualified claims of modest/substantial/close have no predefined numerical threshold and are not certified.",
        "Month-7 labels were excluded from audited model fitting, calibration, tuning, threshold selection, fairness-parameter selection and configuration-selection procedures. Labels were parsed for validity checks; this is not a claim of literal inaccessibility. The detailed leakage audit is retrospective, not an OS-level access attestation.",
        CI, "Simulated experts, one temporal test period and fixed-dataset trial variation limit generalisation. No new significance test or post-hoc tuning was introduced.",
        "", "## Manuscript reconciliation and remaining gates", "", "See main_manuscript_claim_audit.md. Empirical manuscript contents remain unchanged. Full-study EO reliability/calibration, ablations, group and capacity sensitivity, Pareto, scalability, full audit and final tests remain required."]
    path = out / "audit/main_results_verification.md"
    path.write_text("\n\n".join(lines)+"\n")
    issues = sealed_result_issues(out, "main")
    if issues:
        raise ValueError("Sealed evidence changed during main audit: "+str(issues))
    json_write(out / "audit/main_stage_certificate.json", {"main_stage_verified":True,
        "full_study_publication_authorized":False, "main_manifest_sha256":digest(seal_path),
        "audit_created_utc":datetime.now(timezone.utc).isoformat(),
        "audit_source_sha256":{str(p):digest(p) for p in sorted(Path("scripts").glob("*.py"))},
        "files":{str(p):digest(p) for p in [path, claim_path, claim_path.with_suffix(".csv"), tests_path,
            out/"audit/main_results_provenance.json", out/"audit/main_results_provenance.sha256",
            out/"audit/main_results_manifest.sha256", *sorted(stage.rglob("*"))] if p.is_file()}})
    return path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    parser.add_argument("--wait", action="store_true")
    args = parser.parse_args()
    try:
        if args.wait:
            print("Waiting for the existing main seal and post-main test receipt; no experiments are launched.", flush=True)
            while True:
                seal = args.results / "audit/main_results_manifest.sha256"
                tests = args.results / "audit/main_evaluation_tests.xml"
                if seal.exists() and tests.exists():
                    try:
                        test_counts(tests)
                        break
                    except ET.ParseError:
                        pass
                time.sleep(30)
        print(generate(args.results), flush=True)
    except Exception:
        json_write(args.results / "audit/main_stage_failure.json", {
            "stage":"post-seal scientific audit (not an experimental retry)",
            "time_utc":datetime.now(timezone.utc).isoformat(), "traceback":traceback.format_exc()})
        raise


if __name__ == "__main__":
    main()
