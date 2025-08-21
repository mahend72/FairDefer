"""Guarded paper integration and compilation, without changing the original."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import numpy as np
import pandas as pd

from fairdefer.reporting import format_ci, write_table, report
from fairdefer.utils import digest, json_write
from study_report import write_report
from baf_verification import publication_issues


LABELS = {"main_costs": "tab:main_costs_merged", "tradeoff": "tab:cost_fairness_tradeoff",
          "group_sensitivity": "tab:group_def", "eo_reliability": "tab:eo_reliability_short",
          "ablation": "tab:ablation", "runtime": "tab:runtime_scaling"}


def preflight(out, manuscript):
    issues = []
    path = out / "manifest.json"
    cfg = {}
    if not path.exists():
        issues.append("No run manifest or verified BAF experiments")
    else:
        manifest = json.loads(path.read_text())
        cfg = manifest["config"]
        if cfg.get("dataset_kind") != "baf":
            issues.append("Toy/synthetic fixture results cannot enter the BAF manuscript")
        if cfg["trials"] != 25:
            issues.append("Publication requires 25 trials, not reduced smoke coverage")
        if not Path(cfg["data"]).exists() or digest(cfg["data"]) != manifest["data_sha256"]:
            issues.append("Data missing or hash changed")
        for filename, sha in manifest["source_sha256"].items():
            if not Path(filename).exists() or digest(filename) != sha:
                issues.append("Source changed since run: " + filename)
        # Count every required scenario; merely finding one complete row is insufficient.
        summary_path = out / "processed/summary.csv"
        if not summary_path.exists():
            issues.append("No generated trial summary")
        else:
            summary = pd.read_csv(summary_path)
            expected = {"main": 6*8, "groups": 6*2*2, "ablation": 6*5, "capacities": 6*2*2,
                        "pareto": 6*65, "scalability": 5*4}
            for experiment, count in expected.items():
                subset = summary[summary.experiment == experiment]
                if len(subset) != count or not subset.publication_complete.all():
                    issues.append(f"Incomplete {experiment}: {len(subset)} scenario summaries; need {count} complete 25-trial scenarios")
        for filename in ("pareto.pdf", "eo_reliability.pdf"):
            if not (out / "figures" / filename).exists():
                issues.append("Missing generated figure: " + filename)
    issues.extend(publication_issues(out))
    for asset in ("ijcai19.sty", "named.bst", "ijcai19.bib"):
        if not (manuscript.parent / asset).exists():
            issues.append("Missing original publication asset: " + asset)
    if not shutil.which("latexmk") and not shutil.which("pdflatex"):
        issues.append("No latexmk or pdflatex installation")
    return issues, cfg


def compact_tables(out):
    """After sealing, replay into a temporary directory, never over sealed tables."""
    out = Path(out)
    if (out / "full_study_manifest.json").exists():
        import tempfile
        with tempfile.TemporaryDirectory(prefix="fairdefer-table-replay-") as folder:
            replay = Path(folder)
            _compact_tables(out, replay)
            for name in LABELS:
                saved = out / "paper_tables" / (name + ".tex")
                if not saved.exists() or digest(saved) != digest(replay / (name + ".tex")):
                    raise ValueError("Sealed paper table differs from evidence replay: " + name)
        return
    _compact_tables(out, out / "paper_tables")


def _compact_tables(out, tables):
    """Fixed illustrative secondary regimes, declared before BAF evaluation."""
    summary = pd.read_csv(out / "processed/summary.csv")
    tables.mkdir(exist_ok=True)
    main = summary[summary.experiment == "main"]
    methods = ["FR", "OC", "Random", "OvA", "DeCCaF", "WorkerRates", "FairDefer-0.02", "FairDefer-0.05"]
    wins = pd.read_csv(out / "processed/winrates.csv")
    rows = []
    for (ar, lam), g in main.groupby(["alert_rate", "lambda"]):
        row = [str(ar), str(lam)]
        row += [format_ci(g[g.method == method].iloc[0], "cost_per100") for method in methods]
        win = wins[np.isclose(wins.alert_rate, ar) & np.isclose(wins["lambda"], lam) & (wins.method == "FairDefer-0.05")].iloc[0]
        row.append(f"{100*win.win_rate:.1f}\\%")
        rows.append(row)
    write_table(tables / "main_costs.tex", ["ar", r"$\lambda$", *methods, "Win vs OvA"], rows)
    for name, experiment, lam, methods_keep in (
        ("tradeoff", "main", 0.285, ["DeCCaF", "FairDefer-0.02", "FairDefer-0.05", "OvA"]),
        ("group_sensitivity", "groups", 0.285, ["DeCCaF", "FairDefer-0.05"]),
        ("ablation", "ablation", 0.057, ["DeCCaF", "Only Def", "Only Cost", "Only Conc", "All"])):
        frame = summary[(summary.experiment == experiment) & np.isclose(summary.alert_rate, 0.15)
                        & np.isclose(summary["lambda"], lam) & summary.method.isin(methods_keep)]
        metrics = ["cost_per100", "delta_eo", "delta_def", "delta_cost", "delta_conc"]
        write_table(tables / f"{name}.tex", ["Group", "Method", "Cost/100", r"$\Delta EO$", r"$\Delta def$", r"$\Delta cost$", r"$\Delta conc$"],
                    [[r.grouping, r.method] + [format_ci(r,m) for m in metrics] for _,r in frame.iterrows()])
    runtime = pd.read_csv(out / "processed/runtime.csv")
    write_table(tables / "runtime.tex", ["Batch", "Experts", "Median/p95 (s)", "Median gap", "Optimal", "Feasible"],
        [[str(int(r.batch_size)), str(int(r.experts)), f"{r.runtime_median:.3f}/{r.runtime_p95:.3f}",
          f"{r.gap_median:.4f}", f"{r.optimal_fraction:.2f}", f"{r.feasible_fraction:.2f}"] for _, r in runtime.iterrows()])
    corr = pd.read_csv(out / "processed/eo_reliability.csv")
    corr = corr[np.isclose(corr.alert_rate, 0.15) & np.isclose(corr["lambda"], 0.285)]
    cal = pd.read_csv(out / "processed/calibration_summary.csv")
    cal = cal[np.isclose(cal.alert_rate,0.15) & np.isclose(cal["lambda"],0.285) & (cal.grouping=="age") & (cal.scope=="all_test") & (cal.experts==25)]
    rows = [["Age group " + str(int(r.group)), format_ci(r,"ece"), format_ci(r,"brier"), "--", "--"] for _,r in cal.iterrows()]
    rows += [[r.method, "--", "--", f"{r.pearson:.4f}", f"{r.spearman:.4f}"] for _,r in corr.iterrows()]
    write_table(tables / "eo_reliability.tex", ["Item", "ECE", "Brier", "Pearson", "Spearman"], rows)


def integrate(out, manuscript, cfg):
    compact_tables(out)
    text = manuscript.read_text()
    captions = {
        "main_costs": "Realised cost per 100 alerts, mean and 95\\% Student-t CI across 25 paired trials. The alert-rate column denotes the requested validation operating point, not an assumed test quota. Win rate uses strictly lower realised cost than OvA.",
        "tradeoff": "Realised fairness--utility comparison, alert rate 0.15, lambda 0.285, age groups and balanced capacities. Expected constraints may use slack; see solver artifacts.",
        "group_sensitivity": "Group sensitivity, alert rate 0.15, lambda 0.285, balanced capacities. Mean and 95\\% Student-t CI.",
        "eo_reliability": "Group calibration and descriptive batchwise EO correlations, alert rate 0.15 and lambda 0.285. Undefined correlations are not evidence of agreement.",
        "ablation": "Routing-constraint ablation, alert rate 0.15, lambda 0.057. EO is disabled to isolate the three routing safeguards.",
        "runtime": "Measured solve-time scalability, 25 trials per cell, alert rate 0.15, lambda 0.057. Gap is the median among feasible solves; fractions include all attempts."}
    for name, label in LABELS.items():
        pattern = r"\\begin\{table\*?\}.*?\\end\{table\*?\}"
        matches = [m for m in re.finditer(pattern,text,re.S) if "\\label{" + label + "}" in m.group()]
        if len(matches) != 1:
            raise ValueError(f"Cannot uniquely locate manuscript table {label}")
        fragment = (out / "paper_tables" / f"{name}.tex").as_posix()
        replacement = ("\\begin{table*}[t]\n\\centering\\scriptsize\n\\caption{" + captions[name] + "}\n\\label{" + label + "}\n"
                       "\\resizebox{\\textwidth}{!}{\\input{" + fragment + "}}\n\\end{table*}")
        m = matches[0]
        text = text[:m.start()] + replacement + text[m.end():]
    text = text.replace("{fig2.png}", "{" + (out / "figures/pareto.pdf").as_posix() + "}")
    # Empirical narrative cannot be carried forward merely by replacing tables.
    # Mark review copy explicitly; source paper is never silently rewritten.
    warning = ("\\par\\noindent\\textbf{Experimental review draft:} Tables and figures below are generated from verified artifacts. "
               "The original narrative has not been reinterpreted automatically and may conflict with the new evidence. "
               "Consult the numerical audit before publication.\\par\n")
    text = text.replace("\\section{Results}", warning + "\\section{Results}")
    detail = ("\\section*{Reproducibility record}\n"
              "Results use simulated experts, not real multi-reviewer annotations. Confidence intervals are two-sided Student-t intervals "
              "over 25 trial-level metrics, conditional on the fixed temporal dataset. Calibration uses a disjoint validation half. "
              "Trials vary model and simulation seeds, observed expert labels, batch composition and capacities while paired policies share these inputs. "
              "Alert thresholds are selection-half month-6 score quantiles, frozen before month 7; score ties are included. Achieved test rates, counts and prevalence are retained per trial in the verification artifacts. "
              "The master seed is " + str(cfg["seed"]) + ". Actual hyperparameters, observation assignments and solver slack are retained "
              "in the machine-readable artifacts. Protocol: \\texttt{" + cfg["protocol"].replace("_",r"\_") + "}.\n"
              "\\begin{figure}[t]\\centering\\includegraphics[width=\\linewidth]{" + (out / "figures/eo_reliability.pdf").as_posix() + "}"
              "\\caption{Expected versus realised EO on the same eligible groups; generated from batch-level artifacts.}\\end{figure}\n")
    text = text.replace("\\bibliographystyle{named}", detail + "\\bibliographystyle{named}")
    dest = Path("Fairdefer-generated-review.tex")
    if dest.exists():
        raise FileExistsError(f"Review copy already exists: {dest}; preserve/review it before rebuilding")
    dest.write_text(text)
    return dest


def compile_tex(path, out):
    commands = [["latexmk", "-pdf", "-interaction=nonstopmode", "-halt-on-error", str(path)]] if shutil.which("latexmk") else [
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", str(path)],
        ["bibtex", path.stem],
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", str(path)],
        ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", str(path)]]
    for command in commands:
        result = subprocess.run(command, capture_output=True, text=True)
        (out / "audit" / (command[0] + "-build.log")).write_text(result.stdout + result.stderr)
        if result.returncode:
            raise RuntimeError(f"Compilation failed: {command}")
    log = path.with_suffix(".log").read_text(errors="replace")
    warnings = [line for line in log.splitlines() if re.search(r"undefined|Overfull|Citation.*Warning|Reference.*Warning",line,re.I)]
    json_write(out / "audit/latex_warnings.json", warnings)
    if warnings:
        raise RuntimeError("PDF generated but unresolved references/citations/overflow remain; see latex_warnings.json")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default="results/baf_corrected")
    parser.add_argument("--manuscript", default="Fairdefer-manuscript.tex")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    out, manuscript = Path(args.results), Path(args.manuscript)
    snapshot = out / "audit/manuscript_before_results.tex"
    # Generation must already have performed input verification and produced the
    # explicit claim comparison. Do not regenerate statistics or certificates
    # here, after the final tests, or bypass the pairing gate through report().
    issues, cfg = preflight(out, manuscript)
    data_issues = [i for i in issues if not i.startswith(("Missing original publication asset", "No latexmk"))]
    if not args.check_only and not data_issues and snapshot.exists():
        subprocess.run([sys.executable, "scripts/update_manuscript_results.py", "--results", str(out)], check=True)
        # Scientific checks must happen even when publication assets are absent.
        subprocess.run([sys.executable, "scripts/finalize_science.py", "--results", str(out),
                        "--manuscript", str(manuscript)], check=True)
    scientific_path=out / "audit/scientific_finalization.json"
    science_complete=scientific_path.exists() and json.loads(scientific_path.read_text()).get("complete",False)
    json_write(out / "audit/paper_build.json", {"ready": not issues, "compiled": False, "issues": issues,
               "scientific_validation_complete":science_complete,
               "packaging_status":"unavailable" if issues and not data_issues else "pending"})
    if issues:
        write_report(out)
        if not args.check_only and not data_issues and science_complete:
            print("Scientific study finalized. PDF packaging unavailable:\n- "+"\n- ".join(issues))
            return
        raise SystemExit("Paper build blocked:\n- " + "\n- ".join(issues))
    if not args.check_only:
        path = manuscript if (out / "audit/manuscript_update.json").exists() else integrate(out, manuscript, cfg)
        try:
            compile_tex(path, out)
        except Exception as error:
            json_write(out / "audit/paper_build.json", {"ready": True, "compiled": False, "issues": [str(error)]})
            write_report(out)
            raise
        json_write(out / "audit/paper_build.json", {"ready": True, "compiled": True, "issues": []})
    write_report(out)


if __name__ == "__main__":
    main()
