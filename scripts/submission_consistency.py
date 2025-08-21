"""Replay derived evidence without touching sealed data or rerunning models/solves."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import tempfile

import pandas as pd

from fairdefer.reporting import aggregate_trials
from fairdefer.utils import digest, json_write
from submission_report import make_tables
from submission_narrative import build


def check(out, manuscript=None):
    out=Path(out)
    root=out/"submission"
    p=root/"processed"
    issues=[]
    trials=pd.read_csv(p/"trials.csv")
    summary=pd.read_csv(p/"summary.csv")
    try:
        pd.testing.assert_frame_equal(aggregate_trials(trials,25),summary,check_dtype=False,
                                      check_exact=False,atol=1e-12,rtol=1e-12)
    except AssertionError as e:
        issues.append("Aggregate replay failed: "+str(e)[:300])
    if trials.duplicated(["experiment","scenario"]).any() or "pareto" in set(trials.experiment):
        issues.append("Duplicate or excluded trial in submission")
    cfg=json.loads((out/"manifest.json").read_text())["config"]
    if cfg["dataset_kind"]!="baf" or cfg["splits"]["test"]!=[7]:
        issues.append("Toy/incorrect temporal data entered submission")
    for source,dest in (("eo_batches.csv","eo_scatter_source.csv"),("eo_reliability.pdf","eo_reliability.pdf")):
        if digest(out/"audit/prediction_validation"/source)!=digest(root/"figures"/dest):
            issues.append("Figure source changed: "+dest)
    claims=pd.read_csv(out/"audit/submission_claim_audit.csv")
    allowed={"SUPPORTED","SUPPORTED WITH REVISION","CONTRADICTED","OMITTED — EXPERIMENT NOT COMPLETED","INSUFFICIENT EVIDENCE"}
    if not set(claims.Status).issubset(allowed) or claims.empty:
        issues.append("Unclassified submission claims")
    with tempfile.TemporaryDirectory(prefix="fairdefer-submission-replay-") as folder:
        temp=Path(folder)
        make_tables(temp/"tables",summary,pd.read_csv(p/"eo_correlations.csv"),pd.read_csv(p/"calibration_summary.csv"),
            pd.read_csv(p/"solver_summary.csv"),pd.read_csv(p/"scalability.csv"),pd.read_csv(p/"paired_comparisons.csv"))
        build(out,temp)
        for path in temp.rglob("*"):
            if path.is_file():
                original=root/path.relative_to(temp)
                if not original.exists() or digest(path)!=digest(original):
                    issues.append("Generated content differs from deterministic replay: "+str(original))
    if manuscript is not None:
        text=Path(manuscript).read_text()
        if r"\input{"+root.as_posix()+"/results.tex}" not in text or r"\input{"+root.as_posix()+"/facts.tex}" not in text:
            issues.append("Manuscript is not connected to sealed result/fact fragments")
        expanded=text+"\n"+(root/"results.tex").read_text()
        for phrase in ("closely tracks realised EO","gives the lowest cost in every setting","fig2.png",
                       "only a modest increase","frontier exhibits","month 8","months 4--6"):
            if phrase.lower() in expanded.lower():
                issues.append("Stale manuscript assertion: "+phrase)
        defined=set(re.findall(r"\\newcommand\{\\(FD[A-Za-z]+)\}",(root/"facts.tex").read_text()))
        used=set(re.findall(r"\\(FD[A-Za-z]+)",expanded))
        if used-defined:
            issues.append("Undefined empirical fact macros: "+str(sorted(used-defined)))
        labels=re.findall(r"\\label\{([^}]+)\}",expanded)
        refs=re.findall(r"\\(?:ref|eqref)\{([^}]+)\}",expanded)
        if len(labels)!=len(set(labels)):
            issues.append("Duplicate LaTeX labels")
        if set(refs)-set(labels):
            issues.append("Undefined LaTeX references: "+str(sorted(set(refs)-set(labels))))
    return {"created_utc":datetime.now(timezone.utc).isoformat(),"passed":not issues,"issues":issues,
        "trials":len(trials),"failed_trials":int((~trials.complete).sum()),
        "claims_reviewed":len(claims),"manuscript_sha256":digest(manuscript) if manuscript else None,
        "interpretation":"Exact derived-file replay, numeric source hashes and stale/structural checks; semantic claims additionally require documented human/agent review"}


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results/baf_corrected"))
    parser.add_argument("--manuscript",type=Path)
    args=parser.parse_args()
    result=check(args.results,args.manuscript)
    json_write(args.results/("audit/submission_consistency_postupdate.json" if args.manuscript else "audit/submission_consistency_preseal.json"),result)
    print(json.dumps(result,indent=2))
    raise SystemExit(bool(result["issues"]))
