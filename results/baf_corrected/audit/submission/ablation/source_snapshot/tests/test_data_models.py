import numpy as np
import pandas as pd
import pytest

from fairdefer.data import Encoder, Partition, ProtocolError, temporal_split, validation_halves
from fairdefer.experts import FEATURES, SyntheticExperts, capacities
from fairdefer.groups import protected_groups
from fairdefer.metrics import calibration, confidence_interval, evaluate
from fairdefer.models import RiskModel, WorkerModels, alert_threshold, undo_weighting


@pytest.fixture
def dataset():
    rng = np.random.default_rng(141)
    n = 2400
    X = pd.DataFrame(rng.normal(size=(n,len(FEATURES))), columns=FEATURES)
    X["customer_age"] = rng.choice([20,30,40,50,60,70], n)
    X["income"] = rng.uniform(0.1, 0.9, n)
    X["category"] = rng.choice(["a", "b"], n)
    X["fraud_bool"] = (rng.random(n) < 0.3).astype(int)
    X["month"] = np.repeat(np.arange(8), n//8)
    return X


SPEC = {"alert": [0,1,2,3], "downstream": [4,5], "validation": [6], "test": [7]}


def test_missing_test_and_overlap_fail(dataset):
    with pytest.raises(ProtocolError, match="missing months"):
        temporal_split(dataset[dataset.month < 7], SPEC)
    with pytest.raises(ProtocolError, match="Overlapping"):
        temporal_split(dataset, {**SPEC, "test": [6]})


def test_preprocessing_training_only(dataset):
    parts = temporal_split(dataset, SPEC)
    with pytest.raises(ProtocolError):
        Encoder().fit(parts["test"])
    encoder = Encoder().fit(parts["alert"])
    changed = parts["test"].X.copy()
    changed["category"] = "unseen"
    changed["income"] = np.nan
    result = encoder.transform(changed)
    assert result.category.isna().all()
    assert (result.income == parts["alert"].X.income.median()).all()
    with pytest.raises(ProtocolError):
        encoder.transform(parts["test"].frame)


def test_expert_determinism_and_structure(dataset):
    part = temporal_split(dataset, SPEC)["downstream"]
    a = SyntheticExperts(25, 4).fit(part)
    b = SyntheticExperts(25, 4).fit(part)
    np.testing.assert_array_equal(a.decisions(part.X, part.y), b.decisions(part.X, part.y))
    idx = np.arange(len(part.frame))[::-3]
    np.testing.assert_array_equal(a.decisions(part.X.iloc[idx], part.y[idx]), a.decisions(part.X, part.y)[idx])
    fn, fp = a.error_probabilities(part.X)
    assert fn.std(axis=0).min() > 0.01 and fp.std(axis=0).min() > 0.01
    assert fn.mean(axis=0).std() > 0.01
    o, d = a.observations(part, 11)
    assert o.min() >= 1 and o.max() <= 25 and d.shape == part.y.shape
    np.testing.assert_array_equal(d, a.decisions(part.X, part.y)[np.arange(len(o)), o-1])


@pytest.mark.parametrize("regime", ["balanced", "skewed"])
def test_capacity_budget(regime):
    h = capacities(1000, 25, 9, regime)
    assert h.sum() == 961
    np.testing.assert_array_equal(h, capacities(1000, 25, 9, regime))


def test_groups_do_not_use_labels(dataset):
    X = dataset.drop(columns=["fraud_bool", "month"])
    for grouping in ("age", "synthetic"):
        a = protected_groups(X, grouping, 50, 4)
        idx = np.arange(len(X))[::7]
        np.testing.assert_array_equal(a[idx], protected_groups(X.iloc[idx], grouping, 50, 4))


def test_weighting_correction():
    p = np.array([0.001,0.2,0.8,0.999])
    lam = 0.057
    q = p/(p + lam*(1-p))
    np.testing.assert_allclose(undo_weighting(q, 1, lam), p)


def test_model_pipeline_no_test_fit_and_determinism(dataset):
    parts = temporal_split(dataset, SPEC)
    sel, cal = validation_halves(parts["validation"], 5)
    assert not set(sel.frame.index) & set(cal.frame.index)
    with pytest.raises(ProtocolError):
        RiskModel().fit(parts["test"], sel, cal, 0.057, 3, trials=1)
    first = RiskModel().fit(parts["downstream"], sel, cal, 0.057, 3, trials=1, threads=1)
    second = RiskModel().fit(parts["downstream"], sel, cal, 0.057, 3, trials=1, threads=1)
    X = parts["test"].X
    np.testing.assert_array_equal(first.predict(X), second.predict(X))
    # Test labels can be permuted without affecting prediction or fitted objects.
    original = first.predict(X)
    parts["test"].test_unlocked = True
    parts["test"].frame["fraud_bool"] = 1-parts["test"].y
    np.testing.assert_array_equal(first.predict(parts["test"].X), original)
    experts = SyntheticExperts(3, 8).fit(parts["downstream"])
    obs = [experts.observations(p, 33) for p in (parts["downstream"], sel, cal)]
    model = WorkerModels().fit(parts["downstream"], sel, cal, obs, 3, 4, trials=1, threads=1)
    auto = (original > 0.1).astype(int)
    fn, fp = model.predict(X, auto)
    assert fn.shape == fp.shape == (300,4)
    np.testing.assert_array_equal(fn[:,0], 1-auto)
    np.testing.assert_array_equal(fp[:,0], auto)
    assert ((fn >= 0) & (fn <= 1)).all()


def test_metric_denominators_and_realised_cost():
    a = np.array([1,0,0,0])
    m = evaluate(np.array([1,0,1,0]), np.array([[0,1],[1,0],[0,1],[0,1]]), a,
                 np.array([0,0,1,1]), np.ones(4)*0.5, np.ones((4,2))*0.3, 0.2, min_mass=0)
    assert m["cost_per100"] == pytest.approx(30)
    assert m["delta_eo"] == 1
    assert m["delta_def"] == 0.5
    assert m["delta_conc"] == 1
    assert m["concentration_all_cases"] == 0.5
    assert calibration([0,1], [0,1])["ece"] == 0
    assert np.isnan(confidence_interval([1])["ci95_half"])


def test_alert_threshold_is_score_only():
    assert alert_threshold(np.arange(100)/100, 0.05) == pytest.approx(0.95)
