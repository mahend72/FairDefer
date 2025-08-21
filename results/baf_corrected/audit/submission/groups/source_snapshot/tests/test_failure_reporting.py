import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

from fairdefer.experiments import run_trial
from fairdefer.reporting import collect, make_tables
from fairdefer.routing import Fairness
from fairdefer.reporting import aggregate_trials

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from baf_verification import all_scenarios_accounted_for, solver_inventory


def test_failed_trials_are_retained_and_not_averaged(tmp_path):
    X = pd.DataFrame({"customer_age": [20,60], "income": [0.5,0.5]})
    bundle = {"seed": 1, "key": "failure_fixture", "fn": np.array([[0.0],[1.0]]),
              "fp": np.zeros((2,1)), "p": np.ones(2), "X": X, "ids": X.index.to_numpy(),
              "y_eval": np.ones(2), "decisions_eval": np.array([[1],[0]]),
              "achieved_alert_rate":1.0}
    cfg = {"age_cutoff":50, "solver":{"scale":10000,"time_limit":1,"workers":1}}
    # No human experts; strict EO is provably infeasible.
    run_trial(cfg, bundle, tmp_path, "main", 0, 0.15, 0.057, "age", "balanced", 2, "Impossible", Fairness(eo=0,min_mass=0))
    trials = list(tmp_path.glob("raw/main/*/trial.csv"))
    assert len(trials) == 1
    row = pd.read_csv(trials[0]).iloc[0]
    assert not row.complete and np.isnan(row.cost_per100)
    (tmp_path / "manifest.json").write_text(json.dumps({"config":{"trials":25}}))
    artifacts = collect(tmp_path)
    summary = make_tables(tmp_path, artifacts)
    assert summary.trials_complete.iloc[0] == 0
    assert np.isnan(summary.cost_per100_mean.iloc[0])


def test_unknown_is_separate_from_infeasible_and_optimal(tmp_path):
    folder = tmp_path / "raw/ablation/fixture"
    folder.mkdir(parents=True)
    statuses = ["OPTIMAL", "FEASIBLE", "UNKNOWN", "INFEASIBLE", "MODEL_INVALID", "NOT_APPLICABLE"]
    logs = [dict(batch=i, solver_status=status, feasible=status in ("OPTIMAL", "FEASIBLE", "NOT_APPLICABLE"),
                 optimal=status=="OPTIMAL", solver_runtime=300.015 if status=="UNKNOWN" else 1)
            for i, status in enumerate(statuses)]
    (folder / "solver.json").write_text(json.dumps(logs))
    rows, counts = solver_inventory(tmp_path, 300)
    assert counts["routing_solver_calls"] == 5
    assert counts["proven_optimal_batches"] == 1
    assert counts["nonoptimal_feasible_batches"] == 1
    assert counts["unknown_without_incumbent_batches"] == 1
    assert counts["infeasible_batches"] == 1
    assert counts["model_invalid_batches"] == 1
    unknown = rows[rows.solver_status=="UNKNOWN"].iloc[0]
    assert unknown.timeout_by_runtime_rule and not unknown.infeasible
    assert not unknown.has_trial_record  # Orphan failure logs remain visible.


def test_failed_trial_retains_planned_25_but_reports_available_24():
    rows = [dict(experiment="ablation", alert_rate=.05, **{"lambda":.285}, grouping="age",
                 capacity_regime="balanced", batch_size=1000, experts=25, method="All",
                 trial=i, complete=i!=1, cost_per100=float(i) if i!=1 else np.nan)
            for i in range(25)]
    result = aggregate_trials(pd.DataFrame(rows), 25).iloc[0]
    assert result.trials_required == result.trials_observed == 25
    assert result.trials_complete == result.cost_per100_n == 24
    assert result.cost_per100_missing_n == 1
    assert not result.publication_complete
    assert result.cost_per100_mean == np.mean([i for i in range(25) if i!=1])


def test_accounting_complete_does_not_require_imputing_failed_metrics():
    verified = dict(inputs_verified=True, expected_scenarios=25, complete_scenarios=24,
                    failed_scenarios=1, missing_scenarios=[], unexpected_scenarios=[])
    assert all_scenarios_accounted_for(verified)
    assert not all_scenarios_accounted_for({**verified, "failed_scenarios":0})
    assert not all_scenarios_accounted_for({**verified, "missing_scenarios":["missing"]})
    assert not all_scenarios_accounted_for({**verified, "inputs_verified":False})
