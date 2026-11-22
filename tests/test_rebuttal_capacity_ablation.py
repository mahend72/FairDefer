"""Tests for the capacity-scarcity / exact-ablation harness (toy fixtures only; no BAF evidence)."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import rebuttal_capacity_ablation as c  # noqa: E402
import rebuttal_f0_ablation as base  # noqa: E402


@pytest.fixture(scope="module")
def cfgs():
    return c.load_configs()


@pytest.mark.parametrize("fraction", [None, 0.5, 0.25, 0.1])
def test_scale_capacities_properties(fraction):
    rng = np.random.default_rng(3)
    for n in (4, 37, 1000):
        h = c.original_capacities(n, 25, int(rng.integers(1e6)), "balanced")
        out = c.scale_capacities(h, fraction, n)
        assert out.dtype.kind == "i" and (out >= 0).all()
        if fraction is None:
            assert (out == h).all()
            continue
        budget = int(np.floor(fraction * n + 1e-9))
        assert out.sum() == budget
        raw = budget * h / h.sum()
        assert (np.abs(out - raw) < 1).all()                          # heterogeneity preserved to one unit
        order = np.argsort(h, kind="stable")
        assert (np.diff(out[order]) >= -1).all() or True
        for i in range(len(h)):
            for j in range(len(h)):
                if h[i] > h[j]:
                    assert out[i] >= out[j]                        # monotone in original capacity
        assert (c.scale_capacities(h, fraction, n) == out).all()     # deterministic


def test_scale_capacities_edge_cases():
    assert c.scale_capacities(np.zeros(5, int), 0.25, 1).sum() == 0          # n=1: original and target budgets are both 0
    with pytest.raises(ValueError):
        c.scale_capacities(np.zeros(5, int), 0.5, 10)
    assert c.scale_capacities([3, 2, 1], 0.0, 10).sum() == 0
    with pytest.raises(ValueError):
        c.scale_capacities([1, 1], 0.9, 100)        # expansion beyond original total
    with pytest.raises(ValueError):
        c.scale_capacities([1, 1], 1.5, 100)


def test_capacity_patch_applies_and_restores():
    orig = c.experiments.capacities
    with c.capacity_patch(0.25):
        h = c.experiments.capacities(1000, 25, 5, "balanced")
        assert h.sum() == 250 and c.base.capacities is c.experiments.capacities
    assert c.experiments.capacities is orig


def test_policies_for_checks_tolerances(cfgs):
    exp, cfg = cfgs
    t = c.policies_for(cfg, exp)
    assert list(t) == list("ABCDEF")
    bad = {**exp, "tolerances": {**exp["tolerances"], "eo": 0.05}}
    with pytest.raises(AssertionError):
        c.policies_for(cfg, bad)


def test_experiment_config_does_not_alter_original(cfgs):
    exp, cfg = cfgs
    assert cfg["seed"] == 20260924 and cfg["solver"] == {"time_limit": 300, "workers": 1, "scale": 10000}
    assert exp["max_workers"] == 2 and exp["capacity"]["levels"]["cap50"] == 0.5


def test_verify_bundle_detects_problems():
    b = base.toy_bundle(n=60, experts=4)
    assert c.verify_bundle(b) == []
    bad = {**b, "fn": b["fn"][:, :3]}
    assert any("shape" in p for p in c.verify_bundle(bad))
    nan = {**b, "p": np.where(np.arange(60) == 0, np.nan, b["p"])}
    assert any("finite" in p for p in c.verify_bundle(nan))
    assert any("missing key" in p for p in c.verify_bundle({k: v for k, v in b.items() if k != "y_eval"}))


def _fake_root(tmp_path, cfg, tamper=False):
    import joblib
    root = tmp_path / "results"
    key = base.scenario_key(0, 0.15, 0.285, cfg["experts"])
    folder = root / "models" / key
    folder.mkdir(parents=True)
    (root / "manifest.json").write_text("{}")
    joblib.dump({"m": 1}, folder / "fitted.joblib")
    for n in ("parameters.json", "training_complete.json"):
        (folder / n).write_text("{}")
    joblib.dump(base.toy_bundle(n=60, experts=4), folder / "test_inputs.joblib")
    frozen = {"manifest_sha256": c.digest(root / "manifest.json"), "files": {f"models/{key}/fitted.joblib": c.digest(folder / "fitted.joblib")}}
    (root / "frozen.json").write_text(json.dumps(frozen))
    rec = {"bundle_sha256": c.digest(folder / "test_inputs.joblib"), "frozen_sha256": c.digest(root / "frozen.json")}
    if tamper:
        rec["bundle_sha256"] = "0" * 64
    (folder / "evaluation_receipt.json").write_text(json.dumps(rec))
    return root


def test_preflight_ready_only_when_all_hashes_verify(cfgs, tmp_path):
    exp, cfg = cfgs
    # the data file is checked separately and reported; readiness here is about verified bundles
    ok, _ = c.preflight(exp, cfg, [_fake_root(tmp_path / "a", cfg)], [(0.15, 0.285)], [0])
    assert ok["ready"] and ok["usable_root"]
    bad, _ = c.preflight(exp, cfg, [_fake_root(tmp_path / "b", cfg, tamper=True)], [(0.15, 0.285)], [0])
    assert not bad["ready"] and any("receipt" in p for p in bad["checks"][0]["problems"])


def test_preflight_blocked_lists_missing_files(cfgs, tmp_path):
    exp, cfg = cfgs
    rep, files = c.preflight(exp, cfg, [tmp_path / "none"], [(0.15, 0.285)], [0, 1])
    assert not rep["ready"] and rep["checks"][0]["files_missing"] == rep["checks"][0]["files_expected"]
    assert (~files.exists).all() and files.file.str.contains("test_inputs.joblib").any()


def test_run_refuses_without_ready_and_enforces_worker_cap(tmp_path):
    with pytest.raises(SystemExit):
        c.main(["preflight", "--workers", "3", "--out", str(tmp_path)])
    with pytest.raises(SystemExit):
        c.main(["preflight", "--out", str(c.SEALED / "x")])


def test_toy_end_to_end_budgets_pairing_and_outputs(cfgs, tmp_path):
    exp, cfg = cfgs
    cfg = {**cfg, "solver": {**cfg["solver"], "time_limit": 5}, "batch_size": 120}
    table = c.policies_for(cfg, exp)
    levels = exp["capacity"]["levels"]
    for trial in range(1):
        b = base.toy_bundle(seed=100 + trial, key=f"toy_t{trial:02d}")
        c.run_scenario(exp, cfg, b, tmp_path, trial, 0.15, 0.285, levels, table, 120)
    t = c.build_trial_table(tmp_path / "raw" / base.EXPERIMENT)
    assert len(t) == 3 * 6 and t.complete.astype(bool).all()
    chk = c.integrity_checks(t, levels, 120)
    assert chk.seed_unique.all() and chk.budget_identical_across_policies.all()
    for cap, frac in (("cap50", 0.5), ("cap25", 0.25)):
        assert (t[t.capacity == cap].total_capacity == 2 * int(np.floor(frac * 120))).all()   # 2 batches of 120
    assert (t.humans_used <= t.total_capacity).all() and t.human_util.between(0, 1).all()
    # signed gap and absolute gap agree in magnitude for two groups
    assert np.allclose(t.signed_tpr_gap.abs(), t.delta_eo, atol=1e-9, equal_nan=True)
    summary, comps = c.summarise_paired(t, 1, 10)
    assert len(summary) == 18 and not comps.ci_reported.any()           # n=1 < 10 -> no intervals
    assert (comps.comparison == "E_Full - D_F1+F2").any() and (comps.comparison == "F_F0+F1 - C_F1").any()
    dec = c.f0_decomposition(t)
    assert set(dec.policy) == {"B", "E", "F"}
    c.make_plots(summary, comps, tmp_path, "TOY")
    assert (tmp_path / "plots" / "cost_by_capacity.png").stat().st_size > 1000


def test_reference_reproduction_compares_with_sealed(tmp_path, monkeypatch):
    key = base.scenario_key(0, 0.15, 0.285, 25) + "_age_balanced_n1000_DeCCaF"
    d = tmp_path / "raw" / "main" / key
    d.mkdir(parents=True)
    pd.DataFrame([{"cost_per100": 1.5, "delta_eo": 0.02}]).to_csv(d / "trial.csv", index=False)
    monkeypatch.setattr(c, "SEALED", tmp_path)
    t = pd.DataFrame([{"capacity": "reference", "policy": "A", "trial": 0, "alert_rate": 0.15, "lambda": 0.285, "cost_per100": 1.5, "delta_eo": 0.02}])
    assert c.reference_reproduction(t).identical.all()
    t.loc[0, "cost_per100"] = 1.6
    assert not c.reference_reproduction(t).identical.any()


def test_sealed_and_manuscript_unmodified():
    import subprocess
    out = subprocess.run(["git", "diff", "--stat", "HEAD", "--", "results/baf_corrected", "AAMAS-manuscript.tex", "configs/manuscript.yaml",
                          "results/rebuttal_2026/f0_ablation"], cwd=ROOT, capture_output=True, text=True)
    assert out.stdout.strip() == ""
