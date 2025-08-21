"""Deadline scope and operational hold; never changes an experimental setting."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time

from lock_evaluation_results import write_once
from fairdefer.utils import digest

AMENDMENT = Path("docs/submission_scope_amendment.md")
DECISION = "audit/submission_scope_decision.json"


def record_decision(out):
    out = Path(out)
    target = out / DECISION
    if target.exists():
        return load_decision(out)
    if not AMENDMENT.exists():
        raise ValueError("Written submission amendment required")
    if (out / "raw/pareto").exists() or (out / "logs/pareto.log").exists():
        raise ValueError("Cannot attest no prior Pareto execution: inspect existing evidence")
    manifest = json.loads((out / "manifest.json").read_text())
    record = {
        "schema_version": 1,
        "recorded_utc": datetime.now(timezone.utc).isoformat(),
        "authority": "User's five-day submission-scope amendment, 2026-10-01",
        "reason": "Submission deadline and computational feasibility, not Pareto outcomes",
        "amendment_path": str(AMENDMENT), "amendment_sha256": digest(AMENDMENT),
        "run_manifest_sha256": digest(out / "manifest.json"),
        "frozen_sha256": digest(out / "frozen.json"),
        "config_file_sha256": digest("configs/manuscript.yaml"),
        "main_manifest_sha256": digest(out / "audit/main_results_manifest.json"),
        "eo_manifest_sha256": digest(out / "audit/prediction_validation/manifest.json"),
        "experimental_source_sha256": manifest["source_sha256"],
        "state_at_recording": json.loads((out / "study_status.json").read_text()),
        "included_required": ["main", "ablation", "groups", "capacities"],
        "included_derived": ["eo_reliability", "retained_calibration", "solver_slack_audits"],
        "omitted": {"pareto": "9,750 evaluations; approximately 34 compute days versus five-day deadline; zero results observed"},
        "pareto_results_observed": False,
        "pareto_raw_directory_existed": False, "pareto_log_existed": False,
        "conditional": {"scalability": {
            "planned": 500, "launch_budget_hours": 24, "validation_reserve_hours": 48,
            "minimum_hours_before_deadline_to_launch": 72,
            "deadline_utc_provisional": "2026-10-06T22:35:00+00:00",
            "deadline_confirmation_pending": True,
            "rule": "Full unchanged grid or whole-class omission; never a favourable partial subset"}},
        "original_full_study_claimed_complete": False,
        "empirical_manuscript_update_authorized": False,
    }
    content = (json.dumps(record, sort_keys=True, indent=2) + "\n").encode()
    write_once(target, content)
    write_once(target.with_suffix(".sha256"), (hashlib.sha256(content).hexdigest()+"\n").encode())
    return record


def load_decision(out):
    out = Path(out)
    path = out / DECISION
    if digest(path) != path.with_suffix(".sha256").read_text().strip():
        raise ValueError("Submission-scope decision checksum changed")
    record = json.loads(path.read_text())
    for path, expected in ((Path(record["amendment_path"]), record["amendment_sha256"]),
                           (out / "manifest.json", record["run_manifest_sha256"]),
                           (out / "frozen.json", record["frozen_sha256"]),
                           (Path("configs/manuscript.yaml"), record["config_file_sha256"])):
        if digest(path) != expected:
            raise ValueError("Submission scope/frozen provenance changed: " + str(path))
    for name, expected in record["experimental_source_sha256"].items():
        if digest(name) != expected:
            raise ValueError("Frozen experiment source changed: " + name)
    return record


def park_before_excluded_stage(out, stage):
    """Cooperatively park the old controller BEFORE Pareto's run() is called.

    The old parent's status may name its child command 'pareto'; the receipt
    explicitly states that no Pareto evaluation started. No process is killed.
    Do not release this hold implicitly after a timeout or a test result.
    """
    out = Path(out)
    if stage != "pareto" or not ((out / DECISION).exists() or AMENDMENT.exists()):
        return
    try:
        record = load_decision(out)
        if "pareto" not in record["omitted"]:
            raise ValueError("Amendment must explicitly account for Pareto omission")
        if (out / "raw/pareto").exists():
            raise ValueError("Unexpected Pareto raw directory; requires integrity review")
        receipt = {"created_utc": datetime.now(timezone.utc).isoformat(),
            "scope_decision_sha256": digest(out / DECISION), "stage_command": stage,
            "evaluation_started": False, "state": "PARKED_BEFORE_EXCLUDED_EXPERIMENT",
            "reason": record["omitted"]["pareto"],
            "interpretation": "Operational entrypoint hold, not a solver failure or Pareto result"}
        path = out / "audit/submission_pareto_hold.json"
        if not path.exists():
            write_once(path, (json.dumps(receipt, sort_keys=True, indent=2)+"\n").encode())
        print("SUBMISSION HOLD: Pareto computation has NOT started. Original controller parked before excluded experiment; group/capacity outputs preserved.", flush=True)
    except Exception as error:
        # Returning/raising to the old controller would allow later commands.
        print("SUBMISSION HOLD FAILED CLOSED: " + str(error) + "; no Pareto evaluation will run.", flush=True)
    while True:
        time.sleep(30)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    parser.add_argument("--record", action="store_true")
    args = parser.parse_args()
    record = record_decision(args.results) if args.record else load_decision(args.results)
    print(json.dumps(record, indent=2))
