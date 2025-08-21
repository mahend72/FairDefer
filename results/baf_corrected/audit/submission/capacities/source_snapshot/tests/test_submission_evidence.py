"""Fail-closed submission-gate fixtures; these are not experimental results."""
import hashlib
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import submission_evidence as evidence


def fixture(out):
    inventory = {}
    for name in evidence.REQUIRED:
        p = out / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"fixture only")
        inventory[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    planned = {"main":1200, "ablation":750, "groups":600, "capacities":600}
    return {"scope":"deadline_amended_submission", "original_full_study_complete":False,
        "artifact_sha256":inventory, "external_evidence_sha256":{},
        "included_phases":list(planned), "omitted_phases":{"pareto":"deadline"},
        "phase_outcomes":{p:{"planned_scenarios":n,"accounted_scenarios":n,
            "complete_scenarios":n-(5 if p=="ablation" else 0),
            "failed_scenarios":5 if p=="ablation" else 0} for p,n in planned.items()}}


def write_manifest(out, record):
    p = out / "submission_evidence_manifest.json"
    p.write_text(json.dumps(record))
    p.with_suffix(".sha256").write_text(hashlib.sha256(p.read_bytes()).hexdigest())


def test_absent_submission_manifest_blocks_publication(tmp_path):
    assert evidence.submission_manifest_issues(tmp_path)


def test_missing_outputs_cannot_be_sealed(tmp_path, monkeypatch):
    monkeypatch.setattr(evidence, "load_decision", lambda out: {})
    with pytest.raises(ValueError, match="not ready"):
        evidence.seal_submission(tmp_path)
    assert not (tmp_path / "submission_evidence_manifest.json").exists()


def test_seal_detects_replaced_or_added_output_and_preserves_failure_count(tmp_path):
    record = fixture(tmp_path)
    write_manifest(tmp_path, record)
    assert not evidence.submission_manifest_issues(tmp_path)
    assert record["phase_outcomes"]["ablation"]["failed_scenarios"] == 5
    (tmp_path / evidence.REQUIRED[0]).write_text("changed")
    assert any("evidence changed" in e for e in evidence.submission_manifest_issues(tmp_path))
    extra = tmp_path / "raw/groups/extra/trial.csv"
    extra.parent.mkdir(parents=True)
    extra.write_text("unexpected")
    assert any("identities changed" in e for e in evidence.submission_manifest_issues(tmp_path))


@pytest.mark.parametrize("change", ["full_claim", "pareto", "missing_phase", "dropped_failure"])
def test_submission_scope_cannot_silently_expand_or_shrink(tmp_path, change):
    record = fixture(tmp_path)
    if change == "full_claim":
        record["original_full_study_complete"] = True
    elif change == "pareto":
        record["included_phases"].append("pareto")
    elif change == "missing_phase":
        record["included_phases"].remove("capacities")
    else:
        record["phase_outcomes"]["ablation"]["failed_scenarios"] = 0
    write_manifest(tmp_path, record)
    assert evidence.submission_manifest_issues(tmp_path)


def test_existing_seal_is_never_replaced(tmp_path):
    record = fixture(tmp_path)
    write_manifest(tmp_path, record)
    p = tmp_path / "submission_evidence_manifest.json"
    before = p.read_bytes()
    assert evidence.seal_submission(tmp_path) == p
    assert p.read_bytes() == before
    (tmp_path / evidence.REQUIRED[0]).write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        evidence.seal_submission(tmp_path)
    assert p.read_bytes() == before
