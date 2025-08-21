import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from validate_frozen_predictions import batch_details, weighted_brier
from fairdefer.metrics import calibration


def test_saved_assignment_eo_keeps_expected_and_realised_separate():
    frame = pd.DataFrame({"group": [0, 0, 1, 1], "p_hat": [.5] * 4,
        "estimated_fn": [.2, .2, .4, .4], "label_eval": [1, 0, 1, 0], "decision": [1, 0, 0, 1]})
    groups, metrics = batch_details(frame, 1, 1)
    assert metrics["included"]
    assert metrics["expected_eo"] == pytest.approx(.2)
    assert metrics["realised_eo"] == 1
    assert [g["positive_n"] for g in groups] == [1, 1]
    assert [g["expected_positive_mass"] for g in groups] == [1, 1]
    _, excluded = batch_details(frame, 1, 5)
    assert not excluded["included"]
    assert np.isnan(excluded["expected_eo"])


def test_eligible_group_without_observed_positive_is_retained_but_excluded():
    frame = pd.DataFrame({"group": [0, 1], "p_hat": [.8, .9],
        "estimated_fn": [.2, .4], "label_eval": [1, 0], "decision": [1, 0]})
    groups, metrics = batch_details(frame, 1, .5)
    assert len(groups) == 2
    assert metrics["reason"] == "an eligible group has no realised positives"
    assert np.isfinite(metrics["expected_eo"])
    assert np.isnan(metrics["realised_eo"])


def test_group_brier_additive_but_group_ece_not_additive():
    first, second = calibration([0], [.5]), calibration([1], [.5])
    combined = calibration([0, 1], [.5, .5])
    assert weighted_brier(pd.DataFrame([first, second])) == combined["brier"]
    assert combined["ece"] == 0
    assert np.mean([first["ece"], second["ece"]]) == .5
