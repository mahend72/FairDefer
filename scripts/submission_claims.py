"""Reconcile original claims without editing the manuscript or experimental data."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re

import numpy as np
import pandas as pd

from baf_verification import md_table
from fairdefer.utils import digest, json_write
from lock_evaluation_results import write_once


def generate(out):
    out=Path(out)
    if (out/"submission_evidence_manifest.json").exists():
        raise ValueError("Claim audit already sealed")
    paper=Path("Fairdefer-manuscript.tex")
    snapshot=out/"audit/submission_manuscript_before.tex"
    write_once(snapshot,paper.read_bytes())
    text=snapshot.read_text()
    p=out/"submission/processed"
    summary=pd.read_csv(p/"summary.csv")
    runtime=pd.read_csv(p/"scalability.csv")
    eo=pd.read_csv(p/"eo_correlations.csv")
    rows=[]
    def add(location,old,new,status,action,artifact,difference="Not a uniquely comparable numerical estimand"):
        rows.append({"Manuscript location":location,"Existing claim":old,"Submission evidence":new,
            "Difference":difference,"Status":status,"Required revision":action,"Artifact":str(artifact)})
    original=pd.read_csv(out/"audit/main_manuscript_claim_audit.csv")
    for _,r in original.iterrows():
        claim=str(r["Existing claim/value"])
        if claim.startswith(("main cost:","Paired win fraction")):
            status=r.Status
            if claim.startswith("Paired win fraction"):
                old=float(claim.rsplit("|",1)[1].strip())
                actual=float(r["Generated result"])
                status="SUPPORTED" if round(actual,2)==old else "CONTRADICTED"
            add(r["Manuscript location"],claim,r["Generated result"],status,
                "Replace with generated realised Cost/100, Student-t CI and correctly labelled paired fractions",
                r.Artifact,r.Difference)
    # Every secondary-table numeric literal is inventoried; do not infer the
    # missing original regime by finding a numerically similar new observation.
    mapping={"cost_fairness_tradeoff":"operating_points", "group_def":"group_sensitivity",
             "eo_reliability_short":"eo_reliability", "ablation":"ablation"}
    for label,table_name in mapping.items():
        match=re.search(r"\\label\{tab:"+label+r"\}(.*?)\\end\{table\*?\}",text,re.S)
        if not match:
            raise ValueError("Original table missing: "+label)
        line=text[:match.start()].count("\n")+1
        for offset,table_row in enumerate(match.group(1).splitlines()):
            if "&" not in table_row:
                continue
            nums=re.findall(r"(?<![\w])\d+\.\d+",table_row)
            if nums:
                new="All explicit operating regimes and finite n in generated table; original row lacks an unambiguous regime/aggregation mapping"
                status="INSUFFICIENT EVIDENCE"
                if "Agreement" in table_row:
                    f=eo[eo.method.str.startswith("FairDefer")]
                    new=f"No predefined pooled coefficient; FairDefer stratum Pearson [{f.pearson.min():.6g},{f.pearson.max():.6g}], Spearman [{f.spearman.min():.6g},{f.spearman.max():.6g}]"
                    status="CONTRADICTED"
                add(f"{snapshot}:{line+offset}",table_row.strip()+"; literals="+",".join(nums),new,status,
                    "Remove unsupported original cells; replace with explicitly scoped generated evidence",out/"submission/tables"/(table_name+".tex"))
    match=re.search(r"\\label\{tab:runtime_scaling\}(.*?)\\end\{table\}",text,re.S)
    for line in match.group(1).split(r"\\"):
        m=re.search(r"N_b\{=\}(\d+)\$(.+)",line,re.S)
        if not m:
            continue
        size=int(m.group(1))
        for team,cell in zip((5,10,25,50),m.group(2).split("&")[1:]):
            literals=re.findall(r"\d+(?:\.\d+)?",cell)
            r=runtime[(runtime.batch_size==size)&(runtime.experts==team)].iloc[0]
            for metric,literal in zip(("runtime_median","runtime_p95","gap_median"),literals):
                old=float(literal)/(100 if metric=="gap_median" else 1)
                value=float(r[metric])
                precision=len(literal.split(".")[-1]) if "." in literal else 0
                agrees=round(value*(100 if metric=="gap_median" else 1),precision)==float(literal)
                add("tab:runtime_scaling",f"N={size}, J={team}, {metric}: {literal}",value,
                    "SUPPORTED WITH REVISION" if agrees else "CONTRADICTED",
                    "Replace all entries from measured complete grid; specify median gap and optimal fraction",p/"scalability.csv",value-old)
    # Paragraph-level review covers the original abstract/conclusion and each
    # empirical subsection; all original numeric tokens are retained separately.
    start=text.index(r"\section{Experiments}")
    paragraphs=[]
    for m in re.finditer(r"[^\n]+(?:\n(?!\n)[^\n]+)*",text):
        paragraph=m.group()
        if m.start()>=start or any(s in paragraph for s in ("Experiments on the BAF", "preserves feasibility", "proxy is reliable")):
            if re.search(r"(show|report|reduce|increase|calibrat|feasib|dataset|train|wins|lowest|frontier|runtime|temporal|guarantee)",paragraph,re.I):
                if paragraph.startswith((r"\begin{table",r"\begin{figure")):
                    continue  # Cell-level entries above cover these blocks.
                paragraphs.append((text[:m.start()].count("\n")+1,paragraph))
    for line,paragraph in paragraphs:
        lower=paragraph.lower()
        status="SUPPORTED WITH REVISION"
        action="Use precise implemented definitions, actual n, realised/expected distinction and generated values; remove unqualified magnitude/superiority claims"
        artifact=p/"summary.csv"
        evidence="Sealed scenario-specific summary and protocol/provenance; no significance test was predefined"
        if "pareto" in lower or "frontier" in lower:
            status="OMITTED — EXPERIMENT NOT COMPLETED"
            evidence="Entire 9,750-evaluation Pareto class excluded before any outcome; no frontier exists"
            action="Delete frontier section/figure; compare only the two pre-specified main EO operating points"
            artifact=Path("docs/submission_scope_amendment.md")
        elif "closely tracks" in lower or "high pearson" in lower:
            status="CONTRADICTED"
            evidence="Accepted sealed FairDefer correlations weak or negative; mean realised EO comparisons are a separate question"
            artifact=p/"eo_correlations.csv"
        elif "lowest cost in every" in lower or "under two minutes" in lower or "increases smoothly" in lower:
            status="CONTRADICTED"
            evidence="See complete main table and measured scalability: neither universal realised-cost leadership nor monotonic runtime scaling holds"
        elif "well calibrated" in lower or "sensitivity to $(\\delta,m)$" in lower:
            status="INSUFFICIENT EVIDENCE"
            evidence="Group calibration available, overall whole-test ECE unavailable; no denominator/eligibility sensitivity experiment was run"
            action="Remove unsupported assurance/sensitivity claims; retain measured metrics only"
        elif "no access to test" in lower or "before accessing month" in lower:
            evidence="Labels were parsed for validity; audited fitting/selection paths exclude month 7"
            artifact=out/"audit/leakage_audit.json"
        elif "feasibility" in lower and ("preserve" in lower or "guarantee" in lower):
            status="CONTRADICTED"
            evidence="Five ablation trial-policy results unavailable after UNKNOWN with no incumbent; no infeasibility proved"
            artifact=p/"solver_summary.csv"
        add(f"{snapshot}:{line}",paragraph,evidence,status,action,artifact)
    special=[
        ("Abstract/Results/Conclusion","Uniform fairness improvement with only modest cost", "Mean realised EO and deferral improve in specified main comparisons; cost disparity/concentration mixed; no predefined modest/substantial criterion", "CONTRADICTED", "Replace global promotional conclusion with dimension-specific comparisons",p/"paired_tradeoffs.csv"),
        ("Baselines","OvA attributed directly to Verma et al. as evaluated", "Frozen baseline is greedy minimum expected-cost worker with capacity fallback, not a reproduction of the published OvA surrogate-training algorithm", "SUPPORTED WITH REVISION", "State operational baseline definition and limit literature comparison; do not alter baseline",Path("src/fairdefer/baselines.py")),
        ("F0","Calibration/worker accuracy imply expected and realised EO closely align", "No finite-sample realised-fairness guarantee; actual batchwise reliability weak/negative", "SUPPORTED WITH REVISION", "Present proxy assumptions as limitations, not an established guarantee",p/"eo_correlations.csv"),
        ("Scalability","Feasible near-optimal solutions in hardest regimes", "All 500 scalability results feasible; some gaps large and runtimes nonmonotonic", "CONTRADICTED", "Report per-cell median/p95, gap and optimality fractions; retain all difficult cells",p/"scalability.csv"),
        ("Main results","Expected misclassification cost in table caption", "Primary table contains realised held-out cost per 100 alerts; objective is distinct", "SUPPORTED WITH REVISION", "Correct estimand label everywhere",p/"trials.csv"),
        ("Calibration","Overall whole-test ECE", "Not available from retained frozen outputs", "INSUFFICIENT EVIDENCE", "Do not report a numerical value or average group ECE",p/"calibration_summary.csv"),
    ]
    for row in special:
        add(*row)
    frame=pd.DataFrame(rows)
    frame.to_csv(out/"audit/submission_claim_audit.csv",index=False)
    (out/"audit/submission_claim_audit.md").write_text("# Submission manuscript claim reconciliation\n\nOriginal paper retained verbatim in submission_manuscript_before.tex. No numerical resemblance was used to select trials/configurations. Ambiguous original secondary-table estimands are not invented. Statuses are descriptive evidence adjudications, not significance tests.\n\n"+md_table(frame)+"\n")
    numeric=[{"line":i,"literal":m.group(),"context":line} for i,line in enumerate(text.splitlines(),1)
             for m in re.finditer(r"(?<![A-Za-z])\d+(?:\.\d+)?",line)]
    pd.DataFrame(numeric).to_csv(out/"audit/submission_original_numeric_inventory.csv",index=False)
    print(frame.Status.value_counts().to_string())


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results/baf_corrected"))
    generate(parser.parse_args().results)
