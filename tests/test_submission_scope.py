"""Operational-scope fixtures, not empirical FairDefer results."""
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import submission_scope
from submission_stage_runner import scalability_launch_decision


class ParkObserved(BaseException):
    pass


def test_pareto_hold_never_reaches_experiment_and_does_not_release(tmp_path, monkeypatch):
    (tmp_path / "audit").mkdir()
    (tmp_path / submission_scope.DECISION).write_text("fixture")
    monkeypatch.setattr(submission_scope, "load_decision", lambda out: {"omitted":{"pareto":"deadline"}})
    def sleep(seconds):
        assert seconds == 30
        raise ParkObserved
    monkeypatch.setattr(submission_scope.time, "sleep", sleep)
    with pytest.raises(ParkObserved):
        submission_scope.park_before_excluded_stage(tmp_path, "pareto")
    receipt = json.loads((tmp_path / "audit/submission_pareto_hold.json").read_text())
    assert receipt["state"] == "PARKED_BEFORE_EXCLUDED_EXPERIMENT"
    assert not receipt["evaluation_started"]
    assert not (tmp_path / "raw/pareto").exists()


@pytest.mark.parametrize("stage", ["main", "ablation", "groups", "capacities", "scalability"])
def test_hold_does_not_interrupt_included_stages(tmp_path, stage, monkeypatch):
    monkeypatch.setattr(submission_scope, "load_decision", lambda out: pytest.fail("Must not affect included stage"))
    submission_scope.park_before_excluded_stage(tmp_path, stage)
    assert not list(tmp_path.iterdir())


def test_invalid_scope_parks_fail_closed_instead_of_advancing_controller(tmp_path, monkeypatch):
    monkeypatch.setattr(submission_scope, "AMENDMENT", Path(__file__))
    def broken(out):
        raise ValueError("corrupt decision")
    monkeypatch.setattr(submission_scope, "load_decision", broken)
    monkeypatch.setattr(submission_scope.time, "sleep", lambda seconds: (_ for _ in ()).throw(ParkObserved()))
    with pytest.raises(ParkObserved):
        submission_scope.park_before_excluded_stage(tmp_path, "pareto")
    assert not (tmp_path / "raw/pareto").exists()


@pytest.mark.parametrize("hours,expected", [(73,"RUN_FULL_FROZEN_GRID"),(72,"RUN_FULL_FROZEN_GRID"),(71.99,"OMIT_ENTIRE_CLASS"),(-1,"OMIT_ENTIRE_CLASS")])
def test_scalability_decision_depends_only_on_time_budget(hours, expected):
    now = datetime(2026,10,1,tzinfo=timezone.utc)
    scope = {"launch_budget_hours":24, "validation_reserve_hours":48}
    result = scalability_launch_decision(now, now+timedelta(hours=hours), scope)
    assert result["decision"] == expected
    assert not result["uses_experimental_outcomes"]
    assert result["required_hours"] == 72
