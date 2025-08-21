"""Main-stage audit plumbing only; no empirical experiment is run here."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from main_stage_report import completeness, condition_slack, solver_summary, generate
from main_stage_report import test_counts as receipt_counts
from baf_verification import solver_inventory
from fairdefer.experiments import methods_for, scenario_key
from fairdefer.utils import json_write
from fairdefer.utils import digest
from main_stage_gate import wait_for_main_audit
import main_stage_gate


def test_completeness_exposes_missing_duplicates_and_unexpected():
    cfg = yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    cfg.update(trials=1, alert_rates=[.05], lambdas=[.057])
    records = [{"scenario_id":f"{scenario_key(0,.05,.057,25)}_age_balanced_n1000_{method}", "complete":True}
               for method, _ in methods_for(cfg, "main")]
    matrix, counts = completeness(cfg, {"scenarios":records})
    assert counts["actual"] == counts["completed"] == counts["planned"] == 8
    assert not counts["duplicates"] and not counts["missing"] and not counts["unexpected"]
    removed = records.pop()
    records += [records[0], {"scenario_id":"unexpected", "complete":True}]
    _, counts = completeness(cfg, {"scenarios":records})
    assert counts["duplicates"] == counts["missing"] == 1
    assert counts["unexpected"] == ["unexpected"]
    assert counts["missing_keys"] == [removed["scenario_id"]]


def test_solver_audit_is_main_only_and_excludes_nonsolvers(tmp_path):
    logs = [dict(batch=i, solver_status=status, solver_runtime=runtime,
                 optimal=status=="OPTIMAL", feasible=status in ("OPTIMAL","FEASIBLE","NOT_APPLICABLE"),
                 optimality_gap=gap)
            for i, (status,runtime,gap) in enumerate((("OPTIMAL",1,0),("FEASIBLE",300.1,.2),
                                                      ("INFEASIBLE",2,None),("NOT_APPLICABLE",0,None)))]
    json_write(tmp_path / "raw/main/fixture/solver.json", logs)
    other = tmp_path / "raw/ablation/in_progress/solver.json"
    other.parent.mkdir(parents=True)
    other.write_text("deliberately unfinished JSON; must not be read")
    frame, _ = solver_inventory(tmp_path, 300, phase="main")
    summary = solver_summary(frame)
    assert summary["routing_solves"] == 3 and summary["non_solver_baseline_batches"] == 1
    assert summary["optimal"] == summary["feasible_not_proven_optimal"] == summary["infeasible"] == 1
    assert summary["timeouts_by_runtime_rule"] == 1 and summary["runtime_median"] == 2
    assert summary["gap_missing"] == 1


def test_slack_denominators_and_disabled_constraint_are_explicit():
    inventory = pd.DataFrame([dict(scenario="fixture", feasible=feasible, slack_values=json.dumps(values))
        for feasible,values in ((True,{"eo:0:1":0}), (True,{"eo:0:1":.02}), (False,{}))])
    trials = pd.DataFrame([dict(scenario="fixture", alert_rate=.05, **{"lambda":.057},
                               method="FairDefer-0.02", epsilon_eo=.02, epsilon_def=.02, epsilon_cost=np.nan)])
    frame = condition_slack(inventory, trials).set_index("constraint_type")
    assert frame.loc["eo","percent_feasible_using_slack"] == 50
    assert frame.loc["eo","mean_slack"] == .01 and frame.loc["eo","failed_batches"] == 1
    assert not frame.loc["cost","enabled"] and pd.isna(frame.loc["cost","mean_slack"])


def test_post_main_receipt_counts_failures_and_skips(tmp_path):
    path = tmp_path / "tests.xml"
    path.write_text('<testsuites><testsuite tests="8" failures="1" errors="1" skipped="2"/></testsuites>')
    counts = receipt_counts(path)
    assert counts["passed"] == 4 and counts["skipped"] == 2 and not counts["valid"]


def test_main_report_refuses_unsealed_results(tmp_path):
    with pytest.raises(ValueError, match="Main-stage report blocked"):
        generate(tmp_path)
    assert not (tmp_path / "audit/main_results_verification.md").exists()


def test_later_phase_gate_rejects_failed_audit(tmp_path):
    json_write(tmp_path / "audit/main_stage_failure.json", {"error":"fixture failure"})
    with pytest.raises(RuntimeError, match="audit failed"):
        wait_for_main_audit(tmp_path)


def test_later_phase_gate_checks_main_evidence(tmp_path):
    seal = tmp_path / "audit/main_results_manifest.json"
    json_write(seal, {"fixture":"not BAF"})
    evidence = tmp_path / "audit/report.md"
    evidence.write_text("fixture")
    json_write(tmp_path / "audit/main_stage_certificate.json", {"main_stage_verified":True,
        "main_manifest_sha256":digest(seal), "files":{str(evidence):digest(evidence)}})
    wait_for_main_audit(tmp_path)
    evidence.write_text("altered")
    with pytest.raises(RuntimeError, match="evidence changed"):
        wait_for_main_audit(tmp_path)


def test_user_hold_prevents_later_phases_even_with_certificate(tmp_path, monkeypatch):
    json_write(tmp_path / "audit/main_stage_user_hold.json", {"hold":True})
    json_write(tmp_path / "audit/main_stage_certificate.json", {"main_stage_verified":True})
    class HoldObserved(Exception):
        pass
    def waiting(seconds):
        assert seconds == 30
        raise HoldObserved()
    monkeypatch.setattr(main_stage_gate.time, "sleep", waiting)
    with pytest.raises(HoldObserved):
        wait_for_main_audit(tmp_path)
