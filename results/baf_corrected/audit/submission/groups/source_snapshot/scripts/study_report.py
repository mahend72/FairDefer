"""Write the requested end-of-study report directly from actual BAF artifacts."""
import argparse
import json
from pathlib import Path

import pandas as pd


def markdown_table(frame):
    if frame.empty:
        return "No generated observations available.\n"
    def cell(x):
        if pd.isna(x):
            return "Unavailable"
        return str(x).replace("|", "/")
    lines = ["| " + " | ".join(map(str, frame.columns)) + " |",
             "| " + " | ".join(["---"]*len(frame.columns)) + " |"]
    lines += ["| " + " | ".join(cell(x) for x in row) + " |" for row in frame.itertuples(index=False,name=None)]
    return "\n".join(lines) + "\n"


def write_report(out):
    out = Path(out)
    lines = ["# Actual BAF study report", "", "Protocol: upstream months 0–3; downstream months 4–5; validation month 6; final test month 7.",
             "Expert decisions are simulated; this is not a real-human annotation study.", ""]
    for title, name in (("Month counts and fraud prevalence", "month_statistics.csv"),
                         ("Split counts and fraud prevalence", "split_statistics.csv")):
        path = out / "processed" / name
        lines += ["## " + title, "", markdown_table(pd.read_csv(path)) if path.exists() else
                  "Withheld until the complete pipeline is frozen and final evaluation starts.", ""]
    summary = out / "processed/summary.csv"
    if summary.exists():
        frame = pd.read_csv(summary)
        main = frame[frame.experiment == "main"]
        keep = ["alert_rate", "lambda", "method", "cost_per100_mean", "cost_per100_ci95_half",
                "delta_eo_mean", "delta_def_mean", "delta_cost_mean", "delta_conc_mean", "trials_complete", "publication_complete"]
        lines += ["## All generated main results", "", markdown_table(main[[k for k in keep if k in main]]), "",
                  "Cost/100 is realised cost from final routed decisions. CI widths use the Student-t method over trial means.", ""]
        incomplete = frame[~frame.publication_complete]
        lines += [f"Incomplete experiment configurations: {len(incomplete)}. They must not be described as complete 25-trial results.", ""]
    else:
        lines += ["## Main results", "", "No completed main-result summary is available. No toy values have been substituted.", ""]
    claims = out / "audit/main_claims.csv"
    lines += ["## Differences from the supplied manuscript", ""]
    if claims.exists():
        lines += [markdown_table(pd.read_csv(claims)), ""]
    else:
        lines += ["Numerical comparison pending actual experiment artifacts.", ""]
    tests = out / "audit/tests.xml"
    lines += ["## Tests", ""]
    if tests.exists():
        import xml.etree.ElementTree as ET
        suites = ET.parse(tests).getroot().iter("testsuite")
        stats = {k:0 for k in ("tests","failures","errors","skipped")}
        for suite in suites:
            for k in stats:
                stats[k] += int(suite.attrib.get(k,0))
        lines += [str(stats), ""]
    else:
        lines += ["The end-of-study full test suite has not yet run.", ""]
    build_path = out / "audit/paper_build.json"
    lines += ["## Manuscript compilation", ""]
    if build_path.exists():
        build = json.loads(build_path.read_text())
        lines += ["Compiled successfully: " + str(build.get("compiled",False)) + ".", ""]
        lines += ["- " + s for s in build.get("issues",[])]
    else:
        lines += ["No compilation result is available."]
    lines += ["", "## Remaining unsupported claims", "",
              "Consult `audit/all_numeric_tokens.csv` and `audit/manuscript_audit.md` for original claims not uniquely mapped to an experimental scenario.",
              "Configured fairness tolerances are not realised guarantees. Strong expected/realised EO agreement and universally improved utility must not be assumed.",
              "Failed/partial experiments and undefined metrics remain visible in the raw and processed artifacts.", ""]
    out.mkdir(parents=True,exist_ok=True)
    (out / "study_report.md").write_text("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results",default="results/baf_corrected")
    args = parser.parse_args()
    write_report(args.results)
