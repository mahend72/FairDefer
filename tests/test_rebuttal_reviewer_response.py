"""Lightweight checks on the reviewer-response package (reads saved outputs only)."""
import json
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RB = ROOT / "results/rebuttal_2026/f0_ablation"
OUT = RB / "reviewer_response"


def test_required_outputs_exist():
    for n in ("reviewer_evidence_table.csv", "reviewer_response_draft.md", "remaining_limitations.md", "evidence_verification.md"):
        assert (OUT / n).exists() and (OUT / n).stat().st_size > 0


def test_every_number_registry_derived_and_manuscript_matches():
    v = json.loads((OUT / "verification_summary.json").read_text())
    assert v["scan_problems"] == []
    assert v["manuscript_missing"] == []


def test_no_unresolved_placeholders_or_sentinels():
    for n in ("reviewer_response_draft.md", "remaining_limitations.md"):
        t = (OUT / n).read_text()
        assert "{{" not in t and "«" not in t and "»" not in t


def test_guarded_claims():
    t = (OUT / "reviewer_response_draft.md").read_text()
    assert "We did **not** benchmark MIP solvers" in t
    assert "The F1+F2 arm was likewise not run" in t
    assert "not an independent" in t or "do not present F1-only as an independent" in t
    for bad in ("independently responsible", "state-of-the-art baseline is", "outperforms MIP", "faster than"):
        assert bad not in t.replace("faster or better than them", "")


def test_reviewer_mapping_and_placeholders():
    t = (OUT / "reviewer_response_draft.md").read_text()
    assert "W?" not in t
    for i in range(1, 8):
        assert f"**W{i} (" in t
    for r in ("8hAz", "6397", "d4vh", "Ln1K"):
        assert f"## Reviewer {r}" in t
    block = t.split("<!-- T2-INTEGRATION-START -->")[1].split("<!-- T2-INTEGRATION-END -->")[0]
    assert "pending" in block.lower() and "PLACEHOLDER" in t
    import re
    stripped = re.sub(r"6397|8hAz|d4vh|Ln1K|T2-[AB]|W[0-9]|`[^`]*`|Terminal 2", "", block)
    assert not re.findall(r"[0-9]", stripped)          # no bootstrap/calibration numbers yet
    # open items must stay marked open
    for key in ("F0-only and F0+F1 have not been run", "No external fairness-aware allocation method has been evaluated",
                "tighter total budgets were not evaluated and no result is claimed", "Results for tolerances stricter than .02 are not available"):
        assert key in t


def test_classification_four_significant_two_inconclusive():
    e = pd.read_csv(OUT / "reviewer_evidence_table.csv")
    d = e[(e.block == "paired_difference_original_25_trials") & (e.policy_or_comparison == "E-C") & (e.metric == "delta_eo")]
    assert len(d) == 6 and (d.n_valid == 25).all()
    assert int(d.ci_excludes_zero.sum()) == 4


def test_ec_matches_final_verification_table():
    e = pd.read_csv(OUT / "reviewer_evidence_table.csv")
    fv = pd.read_csv(RB / "final_verification/f0_final_verification_table.csv")
    d = e[(e.block == "paired_difference_original_25_trials") & (e.policy_or_comparison == "E-C") & (e.metric == "delta_eo")]
    ref = fv[(fv.metric == "delta_eo") & (fv.solver_filter == "none") & ~fv.analysis_set.str.startswith("excl.")]
    m = d.merge(ref, on=["alert_rate", "lambda"])
    assert len(m) == 6
    np.testing.assert_allclose(m.value, m.mean_E_minus_C, atol=1e-12)
    np.testing.assert_allclose(m.ci_lo, m.ci95_lo, atol=1e-12)


def test_sealed_results_manuscript_and_config_unmodified():
    out = subprocess.run(["git", "diff", "--stat", "HEAD", "--", "results/baf_corrected", "AAMAS-manuscript.tex", "configs"],
                         cwd=ROOT, capture_output=True, text=True)
    assert out.stdout.strip() == ""
