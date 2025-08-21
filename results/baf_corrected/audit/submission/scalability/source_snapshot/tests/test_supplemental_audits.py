"""Audit arithmetic on fixtures; not an empirical experiment."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from supplemental_audits import paired_tradeoffs,slack_summary,dataset_description


def test_slack_zeros_and_failed_batches_are_not_silently_dropped():
    frame=pd.DataFrame([
        dict(experiment="main",scenario="fixture",feasible=True,slack_values=json.dumps({"eo:0:1":0})),
        dict(experiment="main",scenario="fixture",feasible=True,slack_values=json.dumps({"eo:0:1":.04})),
        dict(experiment="main",scenario="fixture",feasible=False,slack_values="{}")])
    row=slack_summary(frame).iloc[0]
    assert row.all_batches==3 and row.failed_batches==1 and row.feasible_batches==2
    assert row.fraction_of_feasible_batches_using_slack==.5
    assert row.slack_mean==row.slack_median==.02 and row.slack_max==.04


def trial_fixture():
    rows=[]
    for trial in range(25):
        for method in ("FairDefer-0.02","FairDefer-0.05","DeCCaF","OvA"):
            rows.append(dict(experiment="main",trial=trial,method=method,complete=True,alert_rate=.05,
                **{"lambda":.057},grouping="age",capacity_regime="balanced",batch_size=1000,experts=25,
                cost_per100=2 if method.startswith("FairDefer") else 1,
                delta_eo=.02,delta_def=.03,delta_cost=.04,delta_conc=.05))
    return pd.DataFrame(rows)


def test_tradeoffs_require_pairing_and_preserve_all_trials():
    frame=trial_fixture()
    with pytest.raises(ValueError,match="verified"):
        paired_tradeoffs(frame,False)
    raw,summary=paired_tradeoffs(frame,True)
    assert len(raw)==100 and len(summary)==4
    assert summary.comparison_valid.all()
    np.testing.assert_allclose(summary.cost_per100_difference_mean,1)
    np.testing.assert_allclose(summary.relative_cost_difference_mean,1)
    np.testing.assert_allclose(summary.delta_eo_difference_mean,0)


def test_failed_pair_does_not_create_favourable_complete_case_mean():
    frame=trial_fixture()
    frame.loc[(frame.method=="FairDefer-0.05") & (frame.trial==7),"complete"]=False
    raw,summary=paired_tradeoffs(frame,True)
    assert len(raw)==100
    affected=summary[summary.method=="FairDefer-0.05"]
    assert not affected.comparison_valid.any()
    assert affected.complete_pairs.eq(24).all()
    assert affected.cost_per100_difference_mean.isna().all()
    assert affected.cost_per100_difference_ci95_half.isna().all()


def test_test_descriptions_cannot_bypass_freeze(tmp_path):
    with pytest.raises(ValueError,match="gate"):
        dataset_description(tmp_path)
