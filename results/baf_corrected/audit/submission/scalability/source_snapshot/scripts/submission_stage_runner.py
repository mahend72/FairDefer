"""Watch existing group/capacity work; audit it; conditionally run frozen scaling.

Never starts/restarts group or capacity evaluation, and never invokes Pareto.
This operational runner writes only submission receipts/audits and, if admitted
before any scalability outcome, invokes the original unchanged scalability grid.
"""
import argparse
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from baf_verification import expected_paths
from fairdefer.utils import digest, json_write
from lock_evaluation_results import write_once
from submission_scope import load_decision
from submission_phase_audit import audit_phase


def scalability_launch_decision(now, deadline, scope):
    """Pure time-budget rule: accepts no utility/fairness/solver outcomes."""
    remaining = (deadline-now).total_seconds()/3600
    required = scope["launch_budget_hours"] + scope["validation_reserve_hours"]
    return {"decision": "RUN_FULL_FROZEN_GRID" if remaining >= required else "OMIT_ENTIRE_CLASS",
        "decision_utc": now.isoformat(), "deadline_utc": deadline.isoformat(),
        "hours_remaining": remaining, "required_hours": required,
        "runtime_allowance_hours": scope["launch_budget_hours"],
        "validation_reserve_hours": scope["validation_reserve_hours"],
        "uses_experimental_outcomes": False,
        "reason": "Predeclared deadline/headroom rule; unchanged full grid or whole-class omission"}


def original_stage_finished(out, phase):
    try:
        state = json.loads((out / "study_status.json").read_text())
    except json.JSONDecodeError:
        return False  # Concurrent write of the original small status receipt.
    return any(s["stage"] == phase for s in state.get("stages", []))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    args = parser.parse_args()
    out = args.results
    target = out / "audit/submission"
    target.mkdir(parents=True, exist_ok=True)
    lock = (target / "stage_runner.lock").open("a")
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    state = {"started_utc": datetime.now(timezone.utc).isoformat(), "pid": os.getpid(),
             "original_controller_restarted": False, "pareto_run": False, "stages": []}
    status = target / "stage_status.json"
    decision = load_decision(out)
    try:
        for phase in ("ablation", "groups", "capacities"):
            state["active_stage"] = "waiting_for_original_" + phase
            json_write(status, state)
            print(state["active_stage"], flush=True)
            while not original_stage_finished(out, phase):
                time.sleep(30)
            state["active_stage"] = "sealing_and_auditing_" + phase
            json_write(status, state)
            record = audit_phase(out, phase)
            state["stages"].append({"stage": phase, "accounted": record["accounted"],
                "failed": record["failed"], "integrity_passed": True})
            json_write(status, state)
            print("SEALED/AUDITED " + phase + ": " + str(record["accounted"]) + " accounted; " + str(record["failed"]) + " failed retained", flush=True)
        # The original controller is waiting in its next command, not running
        # Pareto. Do not launch a concurrent scalability stage until that is true.
        state["active_stage"] = "waiting_for_pareto_entrypoint_hold"
        json_write(status, state)
        while not (out / "audit/submission_pareto_hold.json").exists():
            time.sleep(30)
        hold = json.loads((out / "audit/submission_pareto_hold.json").read_text())
        if hold["evaluation_started"] or (out / "raw/pareto").exists():
            raise ValueError("Unexpected Pareto execution; stop submission orchestration for review")
        scope = decision["conditional"]["scalability"]
        deadline_record = out / "audit/submission_deadline_confirmation.json"
        deadline_text = (json.loads(deadline_record.read_text())["deadline_utc"] if deadline_record.exists()
                         else scope["deadline_utc_provisional"])
        choice_path = target / "scalability_scope_decision.json"
        if choice_path.exists():
            choice = json.loads(choice_path.read_text())
        else:
            # No partial scalability outcome can enter this launch decision.
            if (out / "raw/scalability").exists() or (out / "logs/scalability.log").exists():
                raise ValueError("Scalability output predates scope decision; do not retry/select")
            choice = scalability_launch_decision(datetime.now(timezone.utc), datetime.fromisoformat(deadline_text), scope)
            choice["deadline_confirmed"] = deadline_record.exists()
            choice["scope_decision_sha256"] = digest(out / "audit/submission_scope_decision.json")
            write_once(choice_path, (json.dumps(choice, sort_keys=True, indent=2)+"\n").encode())
        state["scalability_scope"] = choice
        if choice["decision"] == "RUN_FULL_FROZEN_GRID":
            cfg = json.loads((out / "manifest.json").read_text())["config"]
            expected = {p for p in expected_paths(cfg) if p.startswith("raw/scalability/")}
            observed = {str(p.relative_to(out)) for p in out.glob("raw/scalability/*/trial.csv")}
            if observed != expected:
                log = out / "logs/scalability.log"
                if observed or log.exists():
                    raise ValueError("Prior incomplete scalability attempt preserved; no automatic retry")
                state["active_stage"] = "scalability_full_frozen_grid"
                json_write(status, state)
                environment = {**os.environ, "MPLCONFIGDIR": "/tmp/fairdefer-mpl",
                    "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": str(cfg["model_threads"])}
                with log.open("x") as stream:
                    result = subprocess.run([sys.executable, "scripts/run_experiments.py", "scalability",
                        "--config", "configs/manuscript.yaml"], stdout=stream,
                        stderr=subprocess.STDOUT, env=environment)
                state["scalability_returncode"] = result.returncode
                json_write(status, state)
            record = audit_phase(out, "scalability")
            state["stages"].append({"stage": "scalability", "accounted": record["accounted"],
                "failed": record["failed"], "integrity_passed": True})
        state["active_stage"] = "included_experiments_accounted_awaiting_submission_reconciliation"
        state["experiments_accounted_utc"] = datetime.now(timezone.utc).isoformat()
        state["submission_ready"] = False
        json_write(status, state)
        print("Included experiments sealed and audited. Submission evidence manifest, claim audit, final manuscript and tests still required; original full study not complete.", flush=True)
    except Exception as error:
        state["active_stage"] = "submission_orchestration_blocked"
        state["error"] = type(error).__name__ + ": " + str(error)
        state["submission_ready"] = False
        json_write(status, state)
        raise


if __name__ == "__main__":
    main()
