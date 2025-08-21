"""Seal and replay a completed frozen phase without rerunning any experiment."""
import argparse
from datetime import datetime, timezone
import io
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

import pandas as pd

from baf_verification import verify_inputs, solver_inventory, md_table, CI
from fairdefer.reporting import aggregate_trials
from fairdefer.utils import digest
from lock_evaluation_results import seal_results, sealed_result_issues, write_once
from supplemental_audits import slack_summary
from submission_scope import load_decision

PHASES = ("ablation", "groups", "capacities", "scalability")


def verify_certificate(out, phase):
    out = Path(out)
    path = out / "audit/submission" / phase / "certificate.json"
    record = json.loads(path.read_text())
    if digest(path) != path.with_suffix(".sha256").read_text().strip():
        raise ValueError("Phase certificate checksum mismatch: " + phase)
    if not record["inputs_verified"] or not record["all_scenarios_accounted_for"]:
        raise ValueError("Phase integrity/coverage not certified: " + phase)
    if record["tests"]["failed"] or record["tests"]["errors"] or record["tests"]["skipped"]:
        raise ValueError("Phase integrity tests did not all pass")
    for name, expected in record["artifact_sha256"].items():
        if digest(out / name) != expected:
            raise ValueError("Certified phase artifact changed: " + name)
    issues = sealed_result_issues(out, phase)
    if issues:
        raise ValueError("; ".join(issues))
    return record


def audit_phase(out, phase):
    if phase not in PHASES:
        raise ValueError("Only explicitly included/conditional later phases are supported")
    out = Path(out)
    decision = load_decision(out)
    target = out / "audit/submission" / phase
    certificate = target / "certificate.json"
    if certificate.exists():
        return verify_certificate(out, phase)
    # Raw seal checks exact original scenario identities, including failures.
    raw_seal = seal_results(out, phase)
    target.mkdir(parents=True, exist_ok=True)
    checked = verify_inputs(out, phase=phase, audit_dir=target / "audit")
    if not checked["inputs_verified"] or not checked["all_scenarios_accounted_for"]:
        raise ValueError("Phase replay failed; preserved audit is at " + str(target))
    cfg = json.loads((out / "manifest.json").read_text())["config"]
    raw = json.loads(raw_seal.read_text())
    # Parse exact sealed CSV tokens; failed trial rows remain in this table.
    trials = pd.concat([pd.read_csv(io.StringIO((out / r["raw_result_artifact"]).read_text()))
                        for r in raw["scenarios"]], ignore_index=True)
    summary = aggregate_trials(trials, cfg["trials"])
    trials.to_csv(target / "trials.csv", index=False)
    summary.to_csv(target / "summary.csv", index=False)
    inventory, counts = solver_inventory(out, cfg["solver"]["time_limit"], phase=phase)
    inventory.to_csv(target / "solver_inventory.csv", index=False)
    slack_summary(inventory).to_csv(target / "slack_utilization.csv", index=False)
    failed = trials[~trials.complete]
    failed.to_csv(target / "unavailable_trials.csv", index=False)
    columns = ["alert_rate", "lambda", "grouping", "capacity_regime", "batch_size", "experts", "method",
        "trials_required", "trials_observed", "trials_complete", "publication_complete"]
    for metric in ("cost_per100", "delta_eo", "delta_def", "delta_cost", "delta_conc"):
        columns += [metric+suffix for suffix in ("_n", "_missing_n", "_mean", "_ci95_half")]
    lines = ["# Submission phase audit: " + phase, "",
        f"Planned {raw['planned_scenarios']}; accounted {raw['accounted_scenarios']}; completed {raw['complete_scenarios']}; failed {raw['failed_scenarios']}.", "",
        "Exact planned identities and original raw values are retained in the write-once phase seal. No failed trial is discarded or imputed. UNKNOWN without an incumbent is not INFEASIBLE.", "",
        "## Trial coverage and descriptive aggregates", "", md_table(summary[columns]), "",
        "Each metric reports available n and missing count against the planned 25. Available-case n<25 summaries are descriptive, not complete paired comparisons against n=25. No unequal-coverage superiority claim is authorized.", "", CI, "",
        "## Solver statuses", "", json.dumps(counts, indent=2), "",
        "Timeout flags use recorded runtime at the frozen limit; exact termination cause was not saved. OPTIMAL, FEASIBLE, UNKNOWN and INFEASIBLE remain separate.", "",
        "## Missing full-trial metrics", "", md_table(failed[[c for c in ("scenario", "trial", "seed", "method", "complete", "feasible_fraction", "solver_runtime") if c in failed]]), "",
        "Replay evidence, per-batch statuses, pairing fingerprints and capacity workloads are in audit/. Expected and realised metrics remain distinct. Positive slack and integer-rounding discrepancies remain in solver_inventory.csv.", "",
        "This is one included submission phase, not completion of the original full study."]
    (target / "verification.md").write_text("\n".join(lines)+"\n")
    log = target / "tests.log"
    with log.open("w") as stream:
        status = subprocess.run([sys.executable, "-m", "pytest", "-q",
            "tests/test_routing.py", "tests/test_failure_reporting.py", "tests/test_result_seal.py",
            "tests/test_submission_scope.py", "--junitxml="+str(target / "tests.xml")],
            stdout=stream, stderr=subprocess.STDOUT).returncode
    suites = ET.parse(target / "tests.xml").getroot().findall("testsuite")
    stats = {k: sum(int(s.attrib.get(k, 0)) for s in suites) for k in ("tests", "failures", "errors", "skipped")}
    if status or stats["failures"] or stats["errors"] or stats["skipped"]:
        raise ValueError("Post-phase integrity tests did not all pass: " + str(log))
    # Snapshot the audit implementation rather than requiring later audit-code
    # extensions to mutate a prior certificate or its recorded source hashes.
    for folder in ("scripts", "tests"):
        for source in sorted(Path(folder).glob("*.py")):
            write_once(target / "source_snapshot" / source, source.read_bytes())
    files = {str(p.relative_to(out)): digest(p) for p in target.rglob("*") if p.is_file()}
    for p in (raw_seal, raw_seal.with_suffix(".sha256")):
        files[str(p.relative_to(out))] = digest(p)
    record = {"schema_version": 1, "phase": phase,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "scope_decision_sha256": digest(out / "audit/submission_scope_decision.json"),
        "planned": raw["planned_scenarios"], "accounted": raw["accounted_scenarios"],
        "completed": raw["complete_scenarios"], "failed": raw["failed_scenarios"],
        "inputs_verified": True, "all_scenarios_accounted_for": True,
        "all_trial_metrics_complete": checked["study_complete"],
        "tests": {"passed": stats["tests"]-stats["failures"]-stats["errors"]-stats["skipped"],
                  "failed": stats["failures"], "errors": stats["errors"], "skipped": stats["skipped"]},
        "artifact_sha256": files, "manuscript_replacement_authorized": False}
    write_once(certificate, (json.dumps(record, sort_keys=True, indent=2)+"\n").encode())
    write_once(certificate.with_suffix(".sha256"), (digest(certificate)+"\n").encode())
    return record


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("phase", choices=PHASES)
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    args = parser.parse_args()
    record = audit_phase(args.results, args.phase)
    print(json.dumps({k:v for k,v in record.items() if k!="artifact_sha256"}, indent=2))
