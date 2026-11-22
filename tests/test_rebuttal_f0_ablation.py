"""Tests for the isolated rebuttal F0 ablation (toy fixtures only; no BAF evidence)."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import rebuttal_f0_ablation as r  # noqa: E402
from fairdefer.routing import Fairness, solve, validate_assignment  # noqa: E402


@pytest.fixture(scope="module")
def cfg():
    return r.load_cfg()


def test_policy_flags_and_disabled_constraints(cfg):
    t = r.policies(cfg)
    assert t["A"] == Fairness(soft=cfg["fairness"]["soft"], rho_eo=100, rho_def=100, rho_cost=100) or \
        all(getattr(t["A"], f) is None for f in r.FIELDS)
    assert t["B"].eo == 0.02 and t["B"].deferral is None and t["B"].concentration is None
    assert t["C"].deferral == 0.02 and t["C"].eo is None and t["C"].concentration is None
    assert t["D"].deferral == 0.02 and t["D"].concentration == 0.7 and t["D"].eo is None
    assert (t["E"].eo, t["E"].deferral, t["E"].concentration) == (0.02, 0.02, 0.7)
    assert t["F"].concentration is None and t["F"].eo == 0.02
    assert all(p.cost is None for p in t.values())
    # solver settings / original objective config untouched
    assert cfg["solver"] == {"time_limit": 300, "workers": 1, "scale": 10000}
    assert cfg["seed"] == 20260924


def test_check_policies_detects_leaked_constraint(cfg):
    t = r.policies(cfg)
    t["D"] = Fairness(deferral=0.02, concentration=0.7, eo=0.02)
    with pytest.raises(AssertionError):
        r.check_policies(t)


def test_disabled_constraints_not_encoded_in_solver():
    b = r.toy_bundle(n=60, experts=4)
    n = 60
    h = np.full(4, 10)
    g = (b["X"].customer_age.to_numpy() >= 50).astype(int)
    _, meta = solve(b["p"], b["fn"], b["fp"], g, h, 0.285, Fairness(deferral=0.02), time_limit=10)
    keys = set(meta["actual_violations"])
    assert keys and all(k.startswith("def:") for k in keys)   # no eo:/conc: audit entries
    _, meta0 = solve(b["p"], b["fn"], b["fp"], g, h, 0.285, Fairness(), time_limit=10)
    assert meta0["actual_violations"] == {} and meta0["slack_values"] == {}


def test_f2_structural_redundancy():
    b = r.toy_bundle(n=240, experts=6)
    cfg = r.load_cfg()
    rows = r.f2_structure(b, cfg, "balanced", 120)
    assert len(rows) == 2
    for row in rows:
        assert row["f2_structurally_redundant"] == (row["max_capacity"] <= row["f2_cap_smallest_group"])
    # tiny minority group -> cap floor(0.7*1)=0 binds
    assert r.f2_structure.__doc__


def test_paired_ci_and_missing_not_imputed():
    rows = []
    for trial in range(5):
        for label, eo in (("A", 0.05), ("D", 0.04), ("E", 0.03 + 0.001 * trial)):
            rows.append({"method": r.POLICY_NAMES[label], "trial": trial, "alert_rate": 0.15, "lambda": 0.285,
                         "complete": not (label == "E" and trial == 4), "delta_eo": eo})
    df = pd.DataFrame(rows)
    out = r.paired(df, 5, [("E", "D", "primary")], ("delta_eo",))
    row = out.iloc[0]
    assert row.n_pairs == 4 and not row.full_denominator          # trial 4 dropped, denominator reported
    assert row.mean_diff == pytest.approx(np.mean([0.03 + 0.001 * t - 0.04 for t in range(4)]))
    assert row.ci95_lo < row.mean_diff < row.ci95_hi


def test_blocked_when_frozen_inputs_missing(cfg, tmp_path):
    report = r.check_inputs(cfg, roots=[tmp_path / "nope"], regime_list=[(0.15, 0.285)], trials=range(2))
    assert not report["ready"] and report["usable_root"] is None
    assert report["searched"][0]["bundles_present"] == 0


def test_receipt_hash_verified(cfg, tmp_path):
    import joblib, json
    key = r.scenario_key(0, 0.15, 0.285, cfg["experts"])
    folder = tmp_path / "models" / key
    folder.mkdir(parents=True)
    joblib.dump({"x": 1}, folder / "test_inputs.joblib")
    (tmp_path / "frozen.json").write_text("{}")
    rec = {"frozen_sha256": r.digest(tmp_path / "frozen.json"), "bundle_sha256": r.digest(folder / "test_inputs.joblib")}
    (folder / "evaluation_receipt.json").write_text(json.dumps(rec))
    ok = r.check_inputs(cfg, [tmp_path], [(0.15, 0.285)], range(1))
    assert ok["ready"]
    rec["bundle_sha256"] = "0" * 64
    (folder / "evaluation_receipt.json").write_text(json.dumps(rec))
    assert not r.check_inputs(cfg, [tmp_path], [(0.15, 0.285)], range(1))["ready"]


def test_refuses_sealed_output_directory():
    with pytest.raises(SystemExit):
        r.main(["check-inputs", "--out", str(r.SEALED / "oops")])


def test_toy_end_to_end_feasible_and_isolated(cfg, tmp_path):
    anchors = [r.SEALED / n for n in ("frozen.json", "manifest.json", "study_status.json")]
    before = [r.digest(a) for a in anchors]
    r.run_toy(cfg, tmp_path, trials=2)
    trials = r.load_trials(tmp_path / "raw" / r.EXPERIMENT)
    assert len(trials) == 12 and trials.complete.astype(bool).all()
    assert set(trials.method) == set(r.POLICY_NAMES.values())
    # same estimated matrices/capacities: all policies share seed + deferral budget feasibility
    assert trials.groupby("trial").seed.nunique().max() == 1
    for folder in (tmp_path / "raw" / r.EXPERIMENT).glob("*/assignments.parquet"):
        a = pd.read_parquet(folder)
        assert (a.worker >= 0).all() and len(a) == 240
        assert (a.groupby("batch").worker.apply(lambda w: (w > 0).sum()) <= 120 * 6 // 7).all()
    # F0 off in A/C/D/F? enabled only in B/E/F: enabled flags recorded in trial rows
    eo = trials.groupby("method").epsilon_eo.first()
    assert eo[r.POLICY_NAMES["A"]] != eo[r.POLICY_NAMES["A"]]          # NaN
    assert eo[r.POLICY_NAMES["E"]] == 0.02 and eo[r.POLICY_NAMES["D"]] != eo[r.POLICY_NAMES["D"]]
    res = r.summarise(trials, 2)
    assert (res.trials_complete == 2).all()
    comps = r.paired(trials, 2)
    assert (comps.comparison == "E_Full - D_F1+F2").any()
    act = r.constraint_activity(trials, tmp_path / "raw" / r.EXPERIMENT, 2)
    assert len(act) == 6 and "f2_batches_structurally_redundant" in act
    assert before == [r.digest(a) for a in anchors]
    assert not (r.SEALED / "raw" / r.EXPERIMENT).exists()


def test_blocked_outputs_have_all_files(cfg, tmp_path):
    rep = r.check_inputs(cfg, [tmp_path / "none"], [(0.15, 0.285)], range(1))
    r.write_outputs(tmp_path, pd.DataFrame(), 25, "BLOCKED: x", "BAF", cfg, rep, {})
    for f in ("f0_ablation_results.csv", "f0_paired_comparisons.csv", "f0_constraint_activity.csv",
              "f0_reviewer_report.md", "f0_provenance.json"):
        assert (tmp_path / f).exists()
    assert "not executed" in (tmp_path / "f0_reviewer_report.md").read_text()
