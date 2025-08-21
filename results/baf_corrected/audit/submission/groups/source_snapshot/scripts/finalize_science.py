"""Scientific post-publication checks, independent of any LaTeX installation.

Runs only after the complete BAF audit authorizes manuscript replacement.
Does not train, tune, score new test predictions, change seeds or rerun routing.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import sys

import pandas as pd

from baf_verification import publication_issues, md_table, read_csv
from fairdefer.reporting import report
from fairdefer.utils import digest, json_write


def stale_empirical_issues(text, out, labels):
    """Check manuscript-owned content, not coincidental numbers in citations."""
    issues=[]
    for name,label in labels.items():
        blocks=[m.group() for m in re.finditer(r"\\begin\{table\*?\}.*?\\end\{table\*?\}",text,re.S)
                if "\\label{"+label+"}" in m.group()]
        fragment=(out/"paper_tables"/(name+".tex")).as_posix()
        if len(blocks)!=1 or "\\input{"+fragment+"}" not in blocks[0] or r"\begin{tabular}" in blocks[0]:
            issues.append("Empirical table is not uniquely sourced from generated fragment: "+label)
    if "{fig2.png}" in text:
        issues.append("Stale manually supplied Pareto figure")
    for figure in ("pareto.pdf","eo_reliability.pdf"):
        if "{"+(out/"figures"/figure).as_posix()+"}" not in text:
            issues.append("Missing generated figure reference: "+figure)
    phrases=("gives the lowest cost in every setting", "wins in most settings", "only modest cost increase",
             "only a modest increase", "closely tracks realised EO", "frontier exhibits steep initial gains",
             "remains under two minutes", "substantial reductions in EO gap")
    for phrase in phrases:
        if phrase.lower() in text.lower():
            issues.append("Unqualified legacy empirical assertion remains: "+phrase)
    results=text.split(r"\section{Results}")
    if len(results)!=2:
        issues.append("Cannot uniquely locate Results for stale-number search")
    else:
        prose=results[1].split(r"\subsection{Limitations")[0]
        prose=re.sub(r"\\begin\{table\*?\}.*?\\end\{table\*?\}","",prose,flags=re.S)
        prose=re.sub(r"\\begin\{figure\*?\}.*?\\end\{figure\*?\}","",prose,flags=re.S)
        prose=re.sub(r"\\(?:ref|eqref|label)\{[^}]*\}","",prose)
        prose=re.sub(r"\\(?:includegraphics|input)(?:\[[^\]]*\])?\{[^}]*\}","",prose)
        # Fixed protocol/grid/formula constants, not an empirical-value allowlist.
        specifications={0.,1.,2.,3.,25.,95.,100.,.02,.05,.10,.15,.057,.285,.5,.7,.9}
        for value in re.findall(r"(?<![A-Za-z])\d+(?:\.\d+)?",prose):
            if float(value) not in specifications:
                issues.append("Unmapped numeric literal in Results prose: "+value)
    return issues


def numerical_consistency(out, manuscript):
    from build_paper import LABELS, compact_tables
    text=manuscript.read_text()
    issues=stale_empirical_issues(text,out,LABELS)
    before={name:digest(out/"paper_tables"/(name+".tex")) for name in LABELS
            if (out/"paper_tables"/(name+".tex")).exists()}
    compact_tables(out)
    for name,sha in before.items():
        if digest(out/"paper_tables"/(name+".tex"))!=sha:
            issues.append("Table differed from regenerated numerical evidence: "+name)
    comparison=read_csv(out/"audit/manuscript_comparison.csv")
    json_write(out/"audit/post_update_consistency.json",{
        "passed":not issues,"issues":issues,"manuscript_sha256":digest(manuscript),
        "table_sha256":{name:digest(out/"paper_tables"/(name+".tex")) for name in LABELS},
        "original_claim_comparisons":len(comparison),
        "interpretation":"Generated empirical tables replay exactly; prose search flags unqualified legacy claims and unmapped numeric literals, not a proof of every natural-language assertion"})
    if issues:
        raise RuntimeError("Manuscript consistency audit failed: "+"; ".join(issues))


def integrity_summary(out):
    claims=read_csv(out/"audit/manuscript_comparison.csv")
    supported=claims[claims["Supported?"].str.startswith(("MATCH","YES"),na=False)] if not claims.empty else claims
    changed=claims[claims["Supported?"].str.contains("DISCREPANCY",na=False)] if not claims.empty else claims
    unsupported=claims[claims["Supported?"].str.contains("UNSUPPORTED|NOT CERTIFIED",na=False)] if not claims.empty else claims
    text=["# Final research-integrity summary", "", "Scientific validation is separate from LaTeX packaging. This file is created only after the complete BAF audit, manuscript replacement, post-update full tests, numerical consistency audit and regenerated artifacts.",
        "", "## Experimentally supported claims", "", "All retained numerical table entries are generated from the fixed BAF study, with raw trial/batch observations retained. Point-mean agreement or a paired win fraction is descriptive, not an unperformed significance test.", md_table(supported),
        "", "## Claims that required revision", "", md_table(changed),
        "", "## Unsupported claims removed", "", "Unqualified legacy performance assertions were replaced with evidence-bounded descriptions; ambiguous secondary-table regimes were replaced with explicitly declared regimes. Original values and ambiguity are retained below rather than forced to match.", md_table(unsupported),
        "", "## Implementation limitations", "", "Integer rounding and slack can permit continuous fairness violations; each is logged. Timed search can return feasible nonoptimal incumbents and depends on hardware. The frozen router does not record an exact termination-cause enum; the report distinguishes runtime-at-limit classification from unknown stopping reasons. Artifact/code provenance is auditable but is not an OS-level proof of every data access. The loader parsed month-7 labels for binary validity before the cooperative evaluation gate; fitted/selection paths exclude month 7. The comprehensive leakage audit is retrospective, not a separately saved pre-unlock attestation. Per-model training runtimes and warning streams were not individually recorded and remain unavailable.",
        "", "## Scientific limitations", "", "One fixed temporal BAF dataset and simulated, structured experts do not establish performance with real human reviewers. Trial CIs quantify conditional model/simulation variability, not population-level uncertainty across independent BAF samples. Expected fairness is not a realised fairness guarantee; calibration drift, rare positive groups and undefined gaps/correlations are retained. Synthetic/age proxy groups and the chosen capacity simulation limit generalisation. Repeated test examples across trials make EO correlations descriptive; the Pareto sweep is not used for test-time configuration selection.",
        "", "## Provenance and packaging", "", "See final_artifact_hashes.json, scenario_outcomes.json, post_update_tests.xml, post_update_consistency.json and scientific_finalization.json. PDF availability and missing IJCAI assets are recorded separately in paper_build.json."]
    (out/"audit/research_integrity_summary.md").write_text("\n\n".join(text)+"\n")


def finalize(out, manuscript):
    from build_paper import compact_tables
    issues=publication_issues(out)
    update=out/"audit/manuscript_update.json"
    if not update.exists():
        issues.append("No gated manuscript update exists")
    elif json.loads(update.read_text())["updated_sha256"]!=digest(manuscript):
        issues.append("Manuscript changed outside its recorded update")
    if issues:
        raise RuntimeError("Scientific finalization blocked: "+"; ".join(issues))
    status={"complete":False,"stages":[],"packaging_independent":True}
    path=out/"audit/scientific_finalization.json"
    json_write(path,status)
    log=out/"audit/post_update_tests.log"
    with log.open("w") as stream:
        result=subprocess.run([sys.executable,"-m","pytest","-q","--junitxml="+str(out/"audit/post_update_tests.xml")],
                              stdout=stream,stderr=subprocess.STDOUT)
    status["stages"].append({"stage":"post_update_full_tests","returncode":result.returncode})
    json_write(path,status)
    if result.returncode:
        raise RuntimeError("Post-update full test suite failed; see "+str(log))
    numerical_consistency(out,manuscript)
    status["stages"].append({"stage":"numerical_consistency_and_stale_value_search","returncode":0})
    # Reuse saved predictions/assignments; this is not another test evaluation.
    before=json.loads((out/"audit/baf_verification_certificate.json").read_text())["files"]
    if (out / "full_study_manifest.json").exists():
        from full_study_seal import full_study_issues
        sealed_issues = full_study_issues(out)
        if sealed_issues:
            raise RuntimeError("Full-study seal failed after manuscript update: " + "; ".join(sealed_issues))
        # The full seal includes figures and their source data. Do not overwrite
        # them during a post-update check (PDF metadata alone can change hashes).
        # compact_tables below replays sealed tables into an isolated directory.
    else:
        report(out,out/"audit/manuscript_before_results.tex",figures=True)
    compact_tables(out)
    changed=[name for name,sha in before.items() if not Path(name).exists() or digest(name)!=sha]
    if changed:
        raise RuntimeError("Regeneration changed certified numerical evidence: "+str(changed))
    numerical_consistency(out,manuscript)
    status["stages"].append({"stage":"verify_sealed_figures_and_replay_tables" if (out / "full_study_manifest.json").exists()
                            else "regenerate_all_tables_and_figures", "returncode":0})
    integrity_summary(out)
    manifest=json.loads((out/"manifest.json").read_text())
    hashes={str(p):digest(p) for p in sorted(out.rglob("*")) if p.is_file()
            and "logs" not in p.relative_to(out).parts
            and p.name not in {"final_artifact_hashes.json","scientific_finalization.json","study_status.json","paper_build.json"}}
    hashes[str(manuscript)]=digest(manuscript)
    git=subprocess.run(["git","rev-parse","HEAD"],capture_output=True,text=True)
    state=json.loads((out/"study_status.json").read_text()) if (out/"study_status.json").exists() else {}
    config_path=state.get("config","configs/manuscript.yaml")
    json_write(out/"audit/final_artifact_hashes.json",{
        "configuration":manifest["config"],"config_semantic_source":"manifest.json",
        "manifest_sha256":digest(out/"manifest.json"),"artifact_sha256":hashes,
        "experimental_source_sha256":manifest["source_sha256"],
        "git_commit":git.stdout.strip() if git.returncode==0 else None,
        "git_unavailable_reason":git.stderr.strip() if git.returncode else None,
        "environment":manifest.get("environment"),"master_seed":manifest["config"].get("seed"),
        "config_file_sha256":digest(config_path) if Path(config_path).exists() else None,
        "reproduction_commands":[f".venv/bin/python scripts/run_study.py --config {config_path}"]+
            [f".venv/bin/python scripts/run_experiments.py {phase} --config {config_path}" for phase in ("main","ablation","groups","capacities","pareto","scalability")],
        "publication_source_sha256":{str(p):digest(p) for p in sorted(Path("scripts").glob("*.py"))},
        "excluded_mutable_records":["logs","study_status.json","paper_build.json","scientific_finalization.json","self"]})
    status.update(complete=True,manuscript_sha256=digest(manuscript),
                  final_hash_manifest_sha256=digest(out/"audit/final_artifact_hashes.json"))
    json_write(path,status)
    print("Scientific finalization complete; LaTeX packaging remains a separate check.")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results/baf_corrected"))
    parser.add_argument("--manuscript",type=Path,default=Path("Fairdefer-manuscript.tex"))
    args=parser.parse_args()
    finalize(args.results,args.manuscript)
