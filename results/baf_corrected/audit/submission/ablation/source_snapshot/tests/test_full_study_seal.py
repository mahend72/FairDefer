import hashlib
import json
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import full_study_seal
import build_paper
from baf_verification import publication_issues


def test_full_seal_missing_blocks_publication(tmp_path):
    assert "Missing write-once" in full_study_seal.full_study_issues(tmp_path)[0]
    with pytest.raises(ValueError, match="completed evidence"):
        full_study_seal.seal(tmp_path)
    assert not (tmp_path / "full_study_manifest.json").exists()


def test_full_seal_checks_required_coverage_checksum_and_artifacts(tmp_path, monkeypatch):
    # Isolated fixture: never substitutes for the real BAF publication audit.
    monkeypatch.setattr(full_study_seal, "REQUIRED", ("figure.pdf",))
    figure = tmp_path / "figure.pdf"
    figure.write_bytes(b"fixture figure")
    path = tmp_path / "full_study_manifest.json"
    path.write_text(json.dumps({"schema_version": 1, "scope": "complete_scientific_study",
        "artifact_sha256": {"figure.pdf": hashlib.sha256(figure.read_bytes()).hexdigest()}}))
    path.with_suffix(".sha256").write_text(hashlib.sha256(path.read_bytes()).hexdigest())
    assert not full_study_seal.full_study_issues(tmp_path)
    before = path.read_bytes()
    assert full_study_seal.seal(tmp_path) == path
    assert before == path.read_bytes()
    figure.write_bytes(b"changed")
    assert any("artifact changed" in s for s in full_study_seal.full_study_issues(tmp_path))
    with pytest.raises(ValueError, match="artifact changed"):
        full_study_seal.seal(tmp_path)
    figure.unlink()
    assert full_study_seal.full_study_issues(tmp_path)


def test_full_seal_cannot_omit_required_evidence(tmp_path):
    path = tmp_path / "full_study_manifest.json"
    path.write_text(json.dumps({"schema_version": 1, "scope": "complete_scientific_study", "artifact_sha256": {}}))
    path.with_suffix(".sha256").write_text(hashlib.sha256(path.read_bytes()).hexdigest())
    assert any("omits required" in s for s in full_study_seal.full_study_issues(tmp_path))


def test_paper_table_replay_never_overwrites_sealed_table(tmp_path, monkeypatch):
    (tmp_path / "full_study_manifest.json").write_text("fixture; integrity gate tested separately")
    tables = tmp_path / "paper_tables"
    tables.mkdir()
    saved = tables / "main.tex"
    saved.write_text("unchanged")
    stamp = saved.stat().st_mtime_ns
    monkeypatch.setattr(build_paper, "LABELS", {"main": "fixture"})
    def replay(out, destination):
        assert destination != tables
        (destination / "main.tex").write_text("unchanged")
    monkeypatch.setattr(build_paper, "_compact_tables", replay)
    build_paper.compact_tables(tmp_path)
    assert saved.stat().st_mtime_ns == stamp
    saved.write_text("tampered")
    with pytest.raises(ValueError, match="differs from evidence replay"):
        build_paper.compact_tables(tmp_path)
    assert saved.read_text() == "tampered"  # Do not 'repair' sealed evidence.


def test_accounted_failure_can_be_preserved_but_cannot_authorize_publication(tmp_path, monkeypatch):
    # Toy seal fixture only. The real mandatory evidence inventory is not changed.
    monkeypatch.setattr(full_study_seal, "REQUIRED", ())
    monkeypatch.setattr(full_study_seal, "sealed_result_issues", lambda *args: [])
    audit = tmp_path / "audit"
    audit.mkdir()
    certificate = dict(study_complete=False, all_scenarios_accounted_for=True,
                       inputs_verified=True, files={}, scripts_sha256={}, tests_sha256={})
    (audit / "baf_verification_certificate.json").write_text(json.dumps(certificate))
    (audit / "all_results_manifest.json").write_text(json.dumps(dict(
        artifact_sha256={}, scenarios=[dict(seed=1)], planned_scenarios=1,
        accounted_scenarios=1, failed_scenarios=1)))
    (audit / "main_results_manifest.json").write_text("fixture")
    (tmp_path / "manifest.json").write_text(json.dumps(dict(config={}, data_sha256="fixture", source_sha256={})))
    (tmp_path / "frozen.json").write_text("fixture")
    failures = audit / "observed_failures"
    failures.mkdir()
    (failures / "fixture.json").write_text('{"status":"UNKNOWN","retry":false}')
    path = full_study_seal.seal(tmp_path)
    saved = json.loads(path.read_text())
    assert saved["failed_scenarios"] == 1
    assert not saved["all_trial_metrics_complete"]
    assert not saved["publication_authorized_by_seal"]
    assert "audit/observed_failures/fixture.json" in saved["artifact_sha256"]
    assert not full_study_seal.full_study_issues(tmp_path)
    import lock_evaluation_results
    monkeypatch.setattr(lock_evaluation_results, "sealed_result_issues", lambda *args: [])
    assert "BAF verification is incomplete or input checks failed" in publication_issues(tmp_path)
