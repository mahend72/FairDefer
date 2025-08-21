"""Write-once audit fixtures, never BAF observations."""
import csv
from dataclasses import asdict
import json
from pathlib import Path
import sys

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import baf_verification
from lock_evaluation_results import seal_results, sealed_result_issues, write_once
from fairdefer.experiments import methods_for, scenario_key
from fairdefer.utils import digest, json_write, seed_for


def fixture(out, monkeypatch, complete=True, phase="main"):
    cfg = yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    method = "OC" if phase == "main" else "DeCCaF"
    key = scenario_key(0, .05, .057, 25) + "_age_balanced_n1000_" + method
    folder = out / "raw" / phase / key
    folder.mkdir(parents=True)
    path = folder / "trial.csv"
    monkeypatch.setattr(baf_verification, "expected_paths", lambda cfg: {str(path.relative_to(out))})
    json_write(out / "manifest.json", {"config":cfg, "source_sha256":{}, "data_sha256":"fixture-only"})
    json_write(out / "frozen.json", {"manifest_sha256":digest(out / "manifest.json")})
    row = dict(scenario=key, experiment=phase, trial=0, seed=seed_for(cfg["seed"], "trial", 0),
               method=method, alert_rate=.05, **{"lambda":.057}, grouping="age", capacity_regime="balanced",
               complete=complete, solver_runtime=0, cost_per100=.25 if complete else "",
               expected_assignment_cost=.03 if complete else "", expected_eo=.01, realised_eo=.04)
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=row)
        writer.writeheader()
        writer.writerow(row)
    (folder / "batches.csv").write_text("fixture batch evidence\n")
    if complete:
        (folder / "assignments.parquet").write_bytes(b"fixture; not a real parquet")
    json_write(folder / "solver.json", [{"solver_status":"NOT_APPLICABLE" if complete else "INFEASIBLE"}])
    return path, cfg


def test_seal_is_write_once_and_retains_distinct_metrics(tmp_path, monkeypatch):
    path, cfg = fixture(tmp_path, monkeypatch)
    target = seal_results(tmp_path)
    original = target.read_bytes()
    row = json.loads(original)["scenarios"][0]
    assert row["raw_trial_values"]["cost_per100"] == "0.25"
    assert row["raw_trial_values"]["expected_assignment_cost"] == "0.03"
    assert row["fairness_configuration"] == asdict(dict(methods_for(cfg, "main"))["OC"])
    assert not sealed_result_issues(tmp_path, "main")
    seal_results(tmp_path)
    assert target.read_bytes() == original
    path.write_text(path.read_text().replace("0.25", "0.5"))
    assert sealed_result_issues(tmp_path, "main")
    with pytest.raises(ValueError, match="Refusing to replace"):
        seal_results(tmp_path)
    assert target.read_bytes() == original


def test_failed_result_is_accounted_not_dropped(tmp_path, monkeypatch):
    fixture(tmp_path, monkeypatch, complete=False)
    seal = json.loads(seal_results(tmp_path).read_text())
    assert seal["accounted_scenarios"] == seal["failed_scenarios"] == 1
    assert seal["complete_scenarios"] == 0
    assert seal["scenarios"][0]["solver_status_counts"] == {"INFEASIBLE":1}


def test_missing_result_does_not_get_sealed(tmp_path, monkeypatch):
    path, _ = fixture(tmp_path, monkeypatch)
    path.unlink()
    with pytest.raises(ValueError, match="not accounted for"):
        seal_results(tmp_path)
    assert not (tmp_path / "audit/main_results_manifest.json").exists()


def test_toy_and_changed_freeze_are_rejected(tmp_path, monkeypatch):
    fixture(tmp_path, monkeypatch)
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    manifest["config"]["dataset_kind"] = "toy"
    json_write(tmp_path / "manifest.json", manifest)
    with pytest.raises(ValueError, match="Toy"):
        seal_results(tmp_path)
    manifest["config"]["dataset_kind"] = "baf"
    manifest["changed"] = True
    json_write(tmp_path / "manifest.json", manifest)
    with pytest.raises(ValueError, match="Frozen manifest changed"):
        seal_results(tmp_path)


def test_missing_seal_blocks_publication_and_no_overwrite(tmp_path):
    assert sealed_result_issues(tmp_path, "main")
    path = tmp_path / "audit/seal"
    write_once(path, b"original")
    with pytest.raises(ValueError, match="Refusing to replace"):
        write_once(path, b"replacement")
    assert path.read_bytes() == b"original"


@pytest.mark.parametrize("phase", ["ablation", "groups", "capacities"])
def test_later_phase_seal_does_not_create_or_replace_main_seal(tmp_path, monkeypatch, phase):
    fixture(tmp_path, monkeypatch, complete=False, phase=phase)
    target = seal_results(tmp_path, phase)
    sealed = json.loads(target.read_text())
    assert sealed["scope"] == phase
    assert sealed["planned_scenarios"] == sealed["accounted_scenarios"] == sealed["failed_scenarios"] == 1
    assert not (tmp_path / "audit/main_results_manifest.json").exists()
    assert not sealed_result_issues(tmp_path, phase)
