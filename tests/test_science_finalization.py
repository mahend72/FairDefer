"""Publication plumbing fixtures, never empirical research observations."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import build_paper
import finalize_science
import update_manuscript_results
import yaml
from baf_verification import solver_inventory
from fairdefer.utils import json_write,digest


def manuscript_fixture(out):
    return ("\\section{Results}\nProtocol uses 25 trials and 95 percent intervals. "
        "\\begin{table*}\\label{tab:main}\\input{"+(out/"paper_tables/main.tex").as_posix()+"}\\end{table*}\n"
        "\\includegraphics{"+(out/"figures/pareto.pdf").as_posix()+"}\n"
        "\\includegraphics{"+(out/"figures/eo_reliability.pdf").as_posix()+"}\n")


def test_stale_search_accepts_generated_only_numbers(tmp_path):
    assert finalize_science.stale_empirical_issues(manuscript_fixture(tmp_path),tmp_path,{"main":"tab:main"})==[]


@pytest.mark.parametrize("stale",["DeCCaF gives the lowest cost in every setting.",
                                 "Measured cost is 4.85.","\\includegraphics{fig2.png}"])
def test_stale_search_rejects_legacy_claims_values_and_figures(tmp_path,stale):
    assert finalize_science.stale_empirical_issues(manuscript_fixture(tmp_path)+stale,tmp_path,{"main":"tab:main"})


def test_stale_search_rejects_inline_empirical_tables(tmp_path):
    text=manuscript_fixture(tmp_path).replace("\\label{tab:main}","\\label{tab:main}\\begin{tabular}{c}4.85\\end{tabular}")
    assert finalize_science.stale_empirical_issues(text,tmp_path,{"main":"tab:main"})


def test_scientific_finalization_requires_prior_audit_and_update(tmp_path):
    with pytest.raises(RuntimeError,match="blocked"):
        finalize_science.finalize(tmp_path,tmp_path/"unwritten.tex")


def test_solver_inventory_includes_orphan_batches_and_distinguishes_timeouts(tmp_path):
    logs=[]
    for i,(status,runtime) in enumerate((("OPTIMAL",.1),("FEASIBLE",300.1),("UNKNOWN",1),("INFEASIBLE",.2))):
        logs.append(dict(batch=i,solver_status=status,solver_runtime=runtime,
            optimal=status=="OPTIMAL",feasible=status in ("OPTIMAL","FEASIBLE"),
            slack_values={"eo:0:1":.01} if status=="FEASIBLE" else {},
            actual_violations={"eo:0:1":.02} if status=="FEASIBLE" else {}))
    json_write(tmp_path/"raw/main/partial/solver.json",logs)
    rows,counts=solver_inventory(tmp_path,300)
    assert len(rows)==4 and not rows.has_trial_record.any()
    assert counts["skipped_scenarios"]==0
    assert counts["infeasible_scenarios"]==1
    assert counts["timeout_by_runtime_rule_batches"]==1
    assert counts["termination_reason_unknown_batches"]==1
    assert counts["nonoptimal_feasible_batches"]==1
    assert counts["slack_used_scenarios"]==1


@pytest.mark.parametrize("sealed", [False, True])
def test_post_update_scientific_sequence_does_not_require_latex(tmp_path,monkeypatch,sealed):
    # Mock scientific evidence to exercise sequencing only, not empirical claims.
    paper=tmp_path/"paper.tex"
    paper.write_text("fixture")
    json_write(tmp_path/"audit/manuscript_update.json",{"updated_sha256":digest(paper)})
    json_write(tmp_path/"audit/baf_verification_certificate.json",{"files":{}})
    json_write(tmp_path/"manifest.json",{"config":{"seed":1},"source_sha256":{}})
    order=[]
    monkeypatch.setattr(finalize_science,"publication_issues",lambda out:[])
    if sealed:
        import full_study_seal
        (tmp_path / "full_study_manifest.json").write_text("fixture")
        monkeypatch.setattr(full_study_seal,"full_study_issues",lambda out:[])
    def tests(*args,**kwargs):
        if args[0][0]=="git":
            return SimpleNamespace(returncode=1,stdout="",stderr="No Git history in fixture")
        order.append("tests")
        assert "pytest" in args[0]
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr(finalize_science.subprocess,"run",tests)
    monkeypatch.setattr(finalize_science,"numerical_consistency",lambda *args:order.append("audit"))
    monkeypatch.setattr(finalize_science,"report",lambda *args,**kwargs:order.append("regenerate"))
    monkeypatch.setattr(build_paper,"compact_tables",lambda *args:order.append("tables"))
    monkeypatch.setattr(finalize_science,"integrity_summary",lambda *args:order.append("summary"))
    finalize_science.finalize(tmp_path,paper)
    assert order==(["tests","audit","tables","audit","summary"] if sealed else
                   ["tests","audit","regenerate","tables","audit","summary"])
    assert json.loads((tmp_path/"audit/scientific_finalization.json").read_text())["complete"]
    hashes=json.loads((tmp_path/"audit/final_artifact_hashes.json").read_text())
    assert hashes["configuration"]=={"seed":1}
    assert hashes["artifact_sha256"][str(paper)]==digest(paper)


def test_actual_manuscript_rewrite_template_has_no_stale_empirical_values(tmp_path,monkeypatch):
    # Exercise the future rewrite on an isolated COPY, with the evidence gate
    # mocked solely for this test. The repository manuscript is never edited.
    archive=Path("results/baf_corrected/audit/manuscript_before_results.tex")
    original=(archive if archive.exists() else Path("Fairdefer-manuscript.tex")).read_text()
    cfg=yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    out=tmp_path/"results"
    (out/"audit").mkdir(parents=True)
    (out/"audit/manuscript_before_results.tex").write_text(original)
    paper=tmp_path/"Fairdefer-manuscript.tex"
    paper.write_text(original)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(update_manuscript_results,"preflight",lambda *args:([],cfg))
    monkeypatch.setattr(build_paper,"compact_tables",lambda *args:None)
    monkeypatch.setattr(sys,"argv",["update_manuscript_results.py","--results",str(out)])
    update_manuscript_results.main()
    revised=paper.read_text()
    assert revised!=original
    assert finalize_science.stale_empirical_issues(revised,out,build_paper.LABELS)==[]
