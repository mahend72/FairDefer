from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest
import yaml

from fairdefer.data import BAF_SPLITS, Partition, ProtocolError, temporal_split, validate_baf_protocol
from fairdefer.experiments import train_scenario, unlock_test, planned_training


def test_configuration_uses_public_baf_range_and_test_seven():
    cfg = yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    assert cfg["splits"] == BAF_SPLITS
    assert cfg["splits"]["test"] == [7]
    df = pd.DataFrame({"month": np.arange(8), "fraud_bool": np.zeros(8), "customer_age": 30})
    validate_baf_protocol(df, cfg["splits"])
    parts = temporal_split(df, cfg["splits"])
    assert set(parts["test"].frame.month) == {7}
    assert set(parts["validation"].frame.month) == {6}
    with pytest.raises(ProtocolError, match="0–7"):
        validate_baf_protocol(df.assign(month=np.arange(1,9)), cfg["splits"])


def test_downloaded_baf_temporal_range_regression():
    path = Path("data/raw/Base.csv")
    if not path.exists():
        pytest.skip("Download BAF to run the data-backed temporal regression")
    # Deliberately reads month metadata only, never test outcomes.
    months = pd.read_csv(path, usecols=["month"]).month
    assert set(months.unique()) == set(range(8))
    assert int((months == 7).sum()) == 96843
    assert BAF_SPLITS["test"] == [7]


def test_test_labels_locked_until_global_freeze(tmp_path):
    test = Partition(pd.DataFrame({"month": [7], "fraud_bool": [1], "customer_age": [40]}), "test")
    with pytest.raises(ProtocolError, match="locked"):
        _ = test.y
    with pytest.raises(ProtocolError, match="frozen"):
        unlock_test({}, {"test": test}, tmp_path)
    assert not test.test_unlocked


def test_training_never_accepts_test_partition(tmp_path):
    with pytest.raises(ProtocolError, match="must not receive"):
        train_scenario({}, {"test": object()}, tmp_path, 0, 0.15, 0.057, 25)


def test_all_model_variants_declared_before_test():
    cfg = yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    plans = planned_training(cfg)
    assert len(plans) == 225
    assert len(set(plans)) == len(plans)
    assert {team for _,_,_,team in plans} == {5,10,25,50}
    assert {trial for trial,_,_,_ in plans} == set(range(25))
