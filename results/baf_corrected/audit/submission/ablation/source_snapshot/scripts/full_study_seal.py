"""Comprehensive write-once publication seal, separate from the main/raw seals.

This gate never trains, scores, routes, rewrites a report or edits a manuscript.
Call only after the full-study reports, claim audit and generated artifacts exist.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

from fairdefer.utils import digest
from lock_evaluation_results import sealed_result_issues, write_once

REQUIRED = (
    "audit/main_results_manifest.json", "audit/main_results_manifest.sha256",
    "audit/main_stage_certificate.json", "audit/all_results_manifest.json",
    "audit/all_results_manifest.sha256", "audit/baf_verification_certificate.json",
    "audit/BAF_verification_report.md", "audit/full_manuscript_claim_audit.md",
    "audit/full_manuscript_claim_audit.csv", "audit/pairing_verification.json",
    "audit/solver_inventory.csv", "audit/slack_utilization.csv",
    "audit/full_training/leakage_audit.json", "audit/full_training/model_scenario_inventory.csv",
    "audit/prediction_validation/manifest.json", "processed/summary.csv",
    "processed/trials.csv", "processed/eo_reliability.csv",
    "processed/calibration_summary.csv", "processed/pareto.csv",
    "processed/runtime.csv", "figures/pareto.pdf", "figures/eo_reliability.pdf",
    "figures/pareto_source.csv", "figures/eo_scatter_source.csv",
    "paper_tables/main_costs.tex", "paper_tables/tradeoff.tex",
    "paper_tables/group_sensitivity.tex", "paper_tables/ablation.tex",
    "paper_tables/eo_reliability.tex", "paper_tables/runtime.tex",
    "audit/main_reporting_source_snapshot/README.md",
    "audit/eo_reconciliation.md", "audit/eo_reconciliation.json",
)


def full_study_issues(out):
    out = Path(out)
    path = out / "full_study_manifest.json"
    if not path.exists():
        return ["Missing write-once full-study manifest; empirical manuscript replacement remains blocked"]
    try:
        record = json.loads(path.read_text())
        issues = []
        if digest(path) != path.with_suffix(".sha256").read_text().strip():
            issues.append("Full-study manifest checksum mismatch")
        if record.get("schema_version") != 1 or record.get("scope") != "complete_scientific_study":
            issues.append("Invalid full-study manifest schema/scope")
        inventory = record.get("artifact_sha256", {})
        for name in REQUIRED:
            if name not in inventory:
                issues.append("Full-study seal omits required evidence: " + name)
        for name, sha in inventory.items():
            p = out / name
            if not p.is_file() or digest(p) != sha:
                issues.append("Sealed full-study artifact changed: " + name)
        actual_trials = {str(p.relative_to(out)) for p in out.glob("raw/*/*/trial.csv")}
        sealed_trials = {name for name in inventory if name.startswith("raw/") and name.endswith("/trial.csv")}
        if actual_trials != sealed_trials:
            issues.append("Full-study trial set differs from its sealed inventory")
        for name, sha in record.get("experimental_source_sha256", {}).items():
            if not Path(name).is_file() or digest(name) != sha:
                issues.append("Frozen experimental source changed: " + name)
        return issues
    except (OSError, ValueError, KeyError) as error:
        return ["Unreadable full-study seal: " + str(error)]


def seal(out):
    out = Path(out)
    path = out / "full_study_manifest.json"
    if path.exists():
        issues = full_study_issues(out)
        if issues:
            raise ValueError("; ".join(issues))
        return path
    missing = [name for name in REQUIRED if not (out / name).is_file()]
    if missing:
        raise ValueError("Full-study sealing requires completed evidence: " + ", ".join(missing))
    issues = []
    for scope in ("main", "all"):
        issues.extend(sealed_result_issues(out, scope))
    certificate = json.loads((out / "audit/baf_verification_certificate.json").read_text())
    if not (certificate.get("all_scenarios_accounted_for") or certificate.get("study_complete")) or not certificate.get("inputs_verified"):
        issues.append("Full-study scenario accounting or input verification is incomplete")
    for name, sha in certificate.get("files", {}).items():
        if not Path(name).is_file() or digest(name) != sha:
            issues.append("Verified full-study evidence changed: " + name)
    if issues:
        raise ValueError("; ".join(issues))
    original = json.loads((out / "manifest.json").read_text())
    raw_seal = json.loads((out / "audit/all_results_manifest.json").read_text())
    if raw_seal["accounted_scenarios"] != raw_seal["planned_scenarios"]:
        raise ValueError("Full-study seal cannot omit planned outcomes")
    # Existing raw seals enumerate every planned record, including failures.
    # Publication readiness is a separate, stricter gate; sealing does not hide them.
    inventory = dict(raw_seal["artifact_sha256"])
    files = {out / name for name in REQUIRED}
    files.update(out / name for name in ("manifest.json", "frozen.json"))
    for directory in ("models", "processed", "tables", "paper_tables", "figures", "audit/prediction_validation",
                      "audit/main_reporting_source_snapshot", "audit/observed_failures"):
        files.update(p for p in (out / directory).rglob("*") if p.is_file())
    files.update(Path(name) for name in certificate.get("files", {}))
    for p in sorted(files):
        inventory[str(p.resolve().relative_to(out.resolve()))] = digest(p)
    git = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True)
    record = {"schema_version": 1, "scope": "complete_scientific_study",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "git_commit": git.stdout.strip() if git.returncode == 0 else None,
        "git_unavailable_reason": git.stderr.strip() if git.returncode else None,
        "main_manifest_sha256": digest(out / "audit/main_results_manifest.json"),
        "configuration": original["config"], "environment": original.get("environment"),
        "dataset_sha256": original["data_sha256"],
        "experimental_source_sha256": original["source_sha256"],
        "audit_source_sha256": {str(p): digest(p) for p in sorted(Path("scripts").glob("*.py"))},
        "trial_seeds": sorted({r["seed"] for r in raw_seal["scenarios"]}),
        "planned_scenarios": raw_seal["planned_scenarios"],
        "accounted_scenarios": raw_seal["accounted_scenarios"],
        "failed_scenarios": raw_seal["failed_scenarios"],
        "all_trial_metrics_complete": bool(certificate.get("study_complete")),
        "publication_authorized_by_seal": False,
        "artifact_sha256": inventory,
        "policy": "Write-once at application level. Later manuscript generation consumes these files; no sealed artifact may be regenerated in place.",
        "excluded_mutable_records": ["logs", "study_status.json", "post-seal test/build/update receipts", "manuscript"],
        "reproduction_commands": [".venv/bin/python scripts/run_study.py --config configs/manuscript.yaml",
            ".venv/bin/python scripts/validate_frozen_predictions.py --results results/baf_corrected",
            ".venv/bin/python scripts/full_study_seal.py --results results/baf_corrected"]}
    content = (json.dumps(record, sort_keys=True, indent=2) + "\n").encode()
    write_once(path, content)
    write_once(path.with_suffix(".sha256"), (hashlib.sha256(content).hexdigest() + "\n").encode())
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if args.verify_only:
        errors = full_study_issues(args.results)
        print(json.dumps({"issues": errors}))
        raise SystemExit(bool(errors))
    result = seal(args.results)
    print(str(result), digest(result))
