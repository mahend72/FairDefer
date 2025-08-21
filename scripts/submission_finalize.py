"""Post-manuscript submission checks; scientific and packaging status are separate."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

from fairdefer.utils import digest, json_write
from lock_evaluation_results import write_once
from submission_consistency import check
from submission_evidence import submission_manifest_issues


def finalize(out, manuscript):
    out,manuscript=Path(out),Path(manuscript)
    issues=submission_manifest_issues(out)
    checked=check(out,manuscript)
    issues.extend(checked["issues"])
    receipt=out/"audit/submission_postupdate_tests.xml"
    counts={}
    if not receipt.exists():
        issues.append("No post-update full tests")
    else:
        suites=list(ET.parse(receipt).getroot().iter("testsuite"))
        counts={k:sum(int(s.get(k,0)) for s in suites) for k in ("tests","failures","errors","skipped")}
        counts["passed"]=counts["tests"]-counts["failures"]-counts["errors"]-counts["skipped"]
        if not counts["tests"] or any(counts[k] for k in ("failures","errors","skipped")):
            issues.append("Post-update tests did not all pass")
        if receipt.stat().st_mtime<manuscript.stat().st_mtime:
            issues.append("Tests predate manuscript update")
    if issues:
        json_write(out/"audit/submission_finalization_blocked.json",{"issues":issues,"tests":counts})
        raise ValueError("Submission scientific checks failed: "+"; ".join(issues))
    text=manuscript.read_text()
    missing=[name for name in ("ijcai19.sty","named.bst","ijcai19.bib") if not (manuscript.parent/name).exists()]
    build={"attempted":False,"compiled":False,"missing_assets":missing,
           "venue_requirements_confirmed":False,"page_limit_verified":False,
           "note":"Target venue/track/page limit and bibliography authenticity require confirmation; no fabricated references or replacement style"}
    if not shutil.which("latexmk"):
        build["missing_toolchain"]="latexmk"
    if not missing and shutil.which("latexmk"):
        with (out/"audit/submission_latex_build.log").open("w") as stream:
            result=subprocess.run(["latexmk","-pdf","-interaction=nonstopmode","-halt-on-error",str(manuscript)],stdout=stream,stderr=subprocess.STDOUT)
        build.update(attempted=True,returncode=result.returncode,compiled=result.returncode==0)
    json_write(out/"audit/submission_packaging.json",build)
    report=out/"audit/BAF_verification_report.md"
    if report.exists():
        write_once(out/"audit/BAF_verification_report_before_submission.md",report.read_bytes())
    report.write_text((out/"audit/submission_verification_report.md").read_text()+
        "\n\n## Submission scientific finalization\n\nThe included amended evidence is sealed; this is NOT completion of the original full study. "
        f"Post-update full tests: {counts['passed']} passed, {counts['failures']} failed, {counts['skipped']} skipped. "
        "Deterministic aggregation/table/prose-fact/figure-source replay and sealed artifact checks passed. "
        "See submission_finalization.json and submission_consistency_postupdate.json. LaTeX packaging remains separate; submission_packaging.json records limitations.\n")
    json_write(out/"audit/submission_consistency_postupdate.json",checked)
    record={"created_utc":datetime.now(timezone.utc).isoformat(),"scope":"deadline_amended_submission",
        "original_full_study_complete":False,"scientific_checks_passed":True,
        "submission_ready":False,"submission_readiness_reason":"Venue, bibliography, PDF/page-limit and final academic packaging review remain separate",
        "manifest_sha256":digest(out/"submission_evidence_manifest.json"),"tests":counts,
        "manuscript_sha256":digest(manuscript),"packaging":build,
        "changed_sections":["Abstract","Introduction feasibility wording","F0 proxy caveat","Experimental setup",
            "Temporal protocol/leakage wording","Implementation details","Results and generated tables",
            "EO reliability/calibration","Ablation","Group and capacity sensitivity","Scalability",
            "Limitations","Conclusion"],
        "removed_unsupported_results":["Pareto frontier/fig2.png","original manual result tables",
            "pooled EO correlation 0.91/0.89","uniform fairness improvement","universal realised-cost leadership",
            "smooth runtime/near-optimality assurances","unexecuted denominator/eligibility sensitivity"],
        "artifact_sha256":{str(p):digest(p) for p in [manuscript,receipt,report,out/"audit/submission_packaging.json",
            out/"audit/submission_consistency_postupdate.json"]}}
    target=out/"audit/submission_finalization.json"
    write_once(target,(json.dumps(record,sort_keys=True,indent=2)+"\n").encode())
    write_once(target.with_suffix(".sha256"),(digest(target)+"\n").encode())
    print(json.dumps({k:v for k,v in record.items() if k!="artifact_sha256"},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results/baf_corrected"))
    parser.add_argument("--manuscript",type=Path,default=Path("Fairdefer-manuscript.tex"))
    args=parser.parse_args()
    finalize(args.results,args.manuscript)
