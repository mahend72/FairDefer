import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from eo_reconciliation import assert_same_population, accepted_evidence


def population():
    common = dict(experiment="fixture", alert_rate=.05, **{"lambda":.057}, grouping="age",
        capacity_regime="balanced", batch_size=1000, experts=25, method="FairDefer-0.02", trial=0, n=1000)
    return pd.DataFrame([
        dict(common, batch=0, included=True, reason="included", expected_eo=.01, realised_eo=.2),
        dict(common, batch=1, included=False, reason="an eligible group has no realised positives", expected_eo=.01, realised_eo=np.nan)])


def test_no_filter_check_accepts_reordering_not_new_selection():
    original = population()
    counts = assert_same_population(original, original.iloc[::-1])
    assert counts["eligible_batches"] == counts["excluded_batches"] == 1
    with pytest.raises(ValueError, match="population changed"):
        assert_same_population(original, original.iloc[:1])


@pytest.mark.parametrize("field,value", [("included", False), ("reason", "post-hoc filter"), ("n", 999)])
def test_no_filter_check_rejects_changed_eligibility_or_counts(field, value):
    original = population()
    changed = original.copy()
    changed.loc[0, field] = value
    with pytest.raises(ValueError, match="metadata changed"):
        assert_same_population(original, changed)


@pytest.mark.parametrize("field", ["expected_eo", "realised_eo"])
def test_no_filter_check_rejects_changed_gap(field):
    original = population()
    changed = original.copy()
    changed.loc[0, field] += .1
    with pytest.raises(AssertionError):
        assert_same_population(original, changed)


def test_no_filter_check_rejects_duplicate_record():
    original = population()
    with pytest.raises(ValueError, match="Duplicate"):
        assert_same_population(original, pd.concat([original, original.iloc[:1]]))


def test_claim_adjudication_refuses_different_evidence(tmp_path):
    root = tmp_path / "audit/prediction_validation"
    root.mkdir(parents=True)
    (root / "manifest.json").write_text("{}")
    with pytest.raises(ValueError, match="Accepted EO seal changed"):
        accepted_evidence(tmp_path)
