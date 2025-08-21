"""Reporting fixtures never enter real BAF result directories."""
import json
from pathlib import Path
import sys

import pandas as pd
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from submission_report import ci_cell, status_summary, slack_conditions


def test_incomplete_ci_always_shows_available_n():
    r = {"cost_per100_mean":1.0,"cost_per100_ci95_half":.1,"cost_per100_n":23}
    assert "n=23" in ci_cell(r,"cost_per100")
    r["cost_per100_n"]=0
    r["cost_per100_mean"]=float("nan")
    assert "n=0" in ci_cell(r,"cost_per100")


def test_unknown_not_misclassified_as_infeasible_or_dropped_from_runtime():
    f=pd.DataFrame({"solver_status":["OPTIMAL","FEASIBLE","UNKNOWN","INFEASIBLE"],
        "feasible":[True,True,False,False],"optimality_gap":[0,.2,None,None],
        "runtime_seconds":[1,300,301,2],"timeout_by_runtime_rule":[False,True,True,False],
        "termination_reason_unknown":[False]*4})
    r=status_summary(f)
    assert r["routing_solves"]==4
    assert r["unknown_without_incumbent"]==r["infeasible"]==r["optimal"]==r["feasible_not_proven_optimal"]==1
    assert r["runtime_median"]==151
    assert r["gap_unavailable_n"]==2


def test_slack_uses_all_feasible_batches_and_keeps_failures_separate():
    f=pd.DataFrame({"experiment":["ablation"]*3,"scenario":["fixture"]*3,
        "feasible":[True,True,False],"slack_values":[json.dumps({"eo:0:1":0}),json.dumps({"eo:0:1":.2}),"{}"],
        "actual_violations":["{}",json.dumps({"eo:0:1":.1}),"{}"]})
    trial=pd.DataFrame([dict(experiment="ablation",scenario="fixture",alert_rate=.05,
        **{"lambda":.057},method="All",grouping="age",capacity_regime="balanced",batch_size=1000,
        experts=25,epsilon_eo=.02,epsilon_def=None,epsilon_cost=None)])
    r=slack_conditions(f,trial).iloc[0]
    assert r.feasible_batches==2 and r.failed_batches==1
    assert r.positive_slack_fraction==.5 and r.slack_mean==pytest.approx(.1)
    assert r.continuous_tolerance_exceedances==1
