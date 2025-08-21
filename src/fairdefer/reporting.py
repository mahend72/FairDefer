"""All numerical outputs derive from trial/batch artifacts; no manuscript constants."""
import json
from pathlib import Path
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .metrics import confidence_interval, correlations
from .utils import digest, json_write

METRICS = ["cost_per100", "delta_eo", "delta_def", "delta_cost", "delta_conc",
           "expected_eo", "realised_eo", "solver_runtime", "optimality_gap",
           "slack_eo", "slack_def", "slack_cost", "stream_cost_per100"]
KEYS = ["experiment", "alert_rate", "lambda", "grouping", "capacity_regime", "batch_size", "experts", "method"]


def collect(out):
    frames = {"trials": [], "batches": [], "calibration": []}
    sources = {}
    for kind, pattern in (("trials", "raw/*/*/trial.csv"), ("batches", "raw/*/*/batches.csv"),
                          ("calibration", "models/*/calibration.csv")):
        for path in sorted(out.glob(pattern)):
            df = pd.read_csv(path)
            df["source_artifact"] = str(path)
            frames[kind].append(df)
            sources[str(path)] = digest(path)
    processed = out / "processed"
    processed.mkdir(parents=True, exist_ok=True)
    result = {}
    for kind, chunks in frames.items():
        df = pd.concat(chunks, ignore_index=True) if chunks else pd.DataFrame()
        result[kind] = df
        df.to_csv(processed / f"{kind}.csv", index=False)
    json_write(processed / "sources.json", sources)
    return result


def aggregate_trials(trials, required_trials):
    rows = []
    for key, group in trials.groupby(KEYS, dropna=False, sort=True):
        if group.trial.duplicated().any():
            raise ValueError(f"Duplicate trial in scenario {key}")
        row = dict(zip(KEYS, key))
        row.update(trials_observed=len(group), trials_required=required_trials,
                   trials_complete=int(group.complete.sum()),
                   publication_complete=bool(len(group) == required_trials and group.complete.all()))
        for metric in METRICS:
            values = group[metric].where(group.complete).to_numpy() if metric in group else np.full(len(group), np.nan)
            row.update({f"{metric}_{k}": v for k, v in confidence_interval(values).items()})
        rows.append(row)
    return pd.DataFrame(rows)


def paired_winrates(trials):
    frame = trials[trials.experiment == "main"]
    keys = [k for k in KEYS if k not in ("method", "experiment")]
    rows = []
    for key, group in frame.groupby(keys, dropna=False):
        pivot = group[group.complete].pivot(index="trial", columns="method", values="cost_per100")
        if "OvA" not in pivot:
            continue
        for method in ("FairDefer-0.02", "FairDefer-0.05"):
            if method not in pivot:
                continue
            paired = pivot[["OvA", method]].dropna()
            rows.append({**dict(zip(keys, key)), "method": method, "paired_trials": len(paired),
                         "win_rate": float((paired[method] < paired.OvA).mean()),
                         "ties": int((paired[method] == paired.OvA).sum())})
    return pd.DataFrame(rows, columns=[*keys, "method", "paired_trials", "win_rate", "ties"])


def pareto_efficient(x, y):
    x, y = np.asarray(x), np.asarray(y)
    return np.array([not np.any((x <= x[i]) & (y >= y[i]) & ((x < x[i]) | (y > y[i]))) for i in range(len(x))])


def pareto_analysis(trials):
    frame = trials[(trials.experiment == "pareto") & trials.complete].copy()
    if frame.empty:
        return pd.DataFrame()
    keys = [k for k in KEYS if k not in ("method", "experiment")] + ["trial"]
    metrics = ["cost_per100", "delta_def", "delta_cost", "delta_conc"]
    ref = frame[frame.method == "DeCCaF"][keys + metrics]
    joined = frame[frame.method != "DeCCaF"].merge(ref, on=keys, suffixes=("", "_reference"), validate="many_to_one")
    joined["normalized_cost_increase"] = (joined.cost_per100 - joined.cost_per100_reference) / joined.cost_per100_reference.replace(0, np.nan)
    joined["fairness_improvement"] = sum((joined[m + "_reference"] - joined[m]) / (joined[m + "_reference"] + 1e-12)
                                           for m in metrics[1:]) / 3
    # Average the paired-trial contrasts before determining the frontier.
    grouping = [k for k in KEYS if k != "experiment"]
    summary = joined.groupby(grouping, dropna=False)[["normalized_cost_increase", "fairness_improvement"]].mean().reset_index()
    summary["paired_trials"] = joined.groupby(grouping, dropna=False).size().to_numpy()
    summary["pareto_efficient"] = False
    for _, g in summary.groupby([k for k in grouping if k != "method"], dropna=False):
        valid = g[["normalized_cost_increase", "fairness_improvement"]].notna().all(axis=1)
        idx = g.index[valid]
        summary.loc[idx, "pareto_efficient"] = pareto_efficient(g.loc[idx, "normalized_cost_increase"], g.loc[idx, "fairness_improvement"])
    return summary


def runtime_summary(batches):
    frame = batches[batches.experiment == "scalability"]
    rows = []
    for (size, experts), group in frame.groupby(["batch_size", "experts"]):
        feasible = group[group.feasible]
        rows.append({"batch_size": size, "experts": experts, "trials": len(group),
                     "runtime_median": group.solver_runtime.median(),
                     "runtime_p95": group.solver_runtime.quantile(0.95),
                     "gap_median": feasible.optimality_gap.median() if len(feasible) else np.nan,
                     "optimal_fraction": group.optimal.mean(), "feasible_fraction": group.feasible.mean()})
    return pd.DataFrame(rows)


def tex_escape(value):
    return str(value).replace("_", r"\_").replace("%", r"\%").replace("&", r"\&")


def format_ci(row, metric):
    mean, half = row.get(metric + "_mean", np.nan), row.get(metric + "_ci95_half", np.nan)
    if not np.isfinite(mean):
        return "--"
    if not np.isfinite(half):
        return f"${mean:.4f}$"
    return f"${mean:.4f} \\pm {half:.4f}$"


def write_table(path, headers, rows):
    if not rows:
        path.write_text(r"\emph{No completed experiment artifacts available.}" + "\n")
        return
    lines = ["% Generated from machine-readable artifacts; do not edit.",
             r"\begin{tabular}{" + "l" * len(headers) + "}", r"\toprule",
             " & ".join(headers) + r" \\", r"\midrule"]
    lines += [" & ".join(row) + r" \\" for row in rows]
    lines += [r"\bottomrule", r"\end{tabular}"]
    path.write_text("\n".join(lines) + "\n")


def make_tables(out, artifacts):
    trials, batches = artifacts["trials"], artifacts["batches"]
    if trials.empty:
        raise ValueError("No trial artifacts; refusing to generate numerical tables")
    required = json.loads((out / "manifest.json").read_text())["config"]["trials"]
    aggregate = aggregate_trials(trials, required)
    aggregate.to_csv(out / "processed/summary.csv", index=False)
    wins = paired_winrates(trials)
    wins.to_csv(out / "processed/winrates.csv", index=False)
    runtime = runtime_summary(batches)
    runtime.to_csv(out / "processed/runtime.csv", index=False)
    pareto = pareto_analysis(trials)
    pareto.to_csv(out / "processed/pareto.csv", index=False)
    table_dir = out / "tables"
    table_dir.mkdir(parents=True, exist_ok=True)
    # Explicit scenario columns prevent silently averaging incompatible regimes.
    scenarios = ["alert_rate", "lambda", "grouping", "capacity_regime", "method"]
    for name, experiment, metrics in (
        ("main_costs", "main", ["cost_per100"]),
        ("tradeoff", "main", ["cost_per100", "delta_eo", "delta_def", "delta_cost", "delta_conc", "slack_eo"]),
        ("group_sensitivity", "groups", ["cost_per100", "delta_def", "delta_cost", "delta_conc"]),
        ("ablation", "ablation", ["cost_per100", "delta_def", "delta_cost", "delta_conc"])):
        frame = aggregate[aggregate.experiment == experiment]
        rows = [[tex_escape(r[s]) for s in scenarios] + [str(int(r.trials_complete))] + [format_ci(r, m) for m in metrics]
                for _, r in frame.iterrows()]
        write_table(table_dir / f"{name}.tex", [tex_escape(s) for s in scenarios] + ["Trials"] + [tex_escape(m) for m in metrics], rows)
    write_table(table_dir / "runtime.tex", ["Batch", "Experts", "Trials", "Median (s)", "p95 (s)", "Gap", "Optimal", "Feasible"],
                [[str(int(r.batch_size)), str(int(r.experts)), str(int(r.trials)), *[f"{r[c]:.4f}" for c in ("runtime_median", "runtime_p95", "gap_median", "optimal_fraction", "feasible_fraction")]] for _, r in runtime.iterrows()])
    corr_rows = []
    # Main batches only: avoid duplicating the same baseline from multiple sweeps.
    if not batches.empty:
        for key, g in batches[batches.experiment == "main"].groupby(KEYS, dropna=False):
            corr_rows.append({**dict(zip(KEYS, key)), **correlations(g.expected_eo, g.realised_eo)})
    corr = pd.DataFrame(corr_rows)
    corr.to_csv(out / "processed/eo_reliability.csv", index=False)
    write_table(table_dir / "eo_reliability.tex", ["Alert", "Lambda", "Method", "Batches", "Pearson", "Spearman"],
                [[str(r.alert_rate), str(r["lambda"]), tex_escape(r.method), str(int(r.n)), f"{r.pearson:.4f}", f"{r.spearman:.4f}"] for _, r in corr.iterrows()])
    cal = artifacts["calibration"]
    cal_rows = []
    if not cal.empty:
        for key, g in cal.groupby(["alert_rate", "lambda", "grouping", "scope", "group", "experts"]):
            row = dict(zip(["alert_rate", "lambda", "grouping", "scope", "group", "experts"], key))
            for metric in ("ece", "brier"):
                row.update({metric + "_" + k: v for k, v in confidence_interval(g[metric]).items()})
            cal_rows.append(row)
    cal_summary = pd.DataFrame(cal_rows)
    cal_summary.to_csv(out / "processed/calibration_summary.csv", index=False)
    write_table(table_dir / "calibration.tex", ["Alert", "Lambda", "Grouping", "Scope", "Group", "ECE", "Brier"],
                [[str(r.alert_rate), str(r["lambda"]), tex_escape(r.grouping), tex_escape(r.scope), str(r.group), format_ci(r,"ece"), format_ci(r,"brier")] for _,r in cal_summary.iterrows()])
    return aggregate


def make_figures(out, artifacts):
    figdir = out / "figures"
    figdir.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300})
    batches = artifacts["batches"]
    frame = batches[batches.experiment == "main"] if not batches.empty else pd.DataFrame()
    if not frame.empty:
        frame[["scenario", "batch", "expected_eo", "realised_eo"]].to_csv(figdir / "eo_scatter_source.csv", index=False)
        fig, ax = plt.subplots(figsize=(5,4), layout="constrained")
        for method, g in frame.groupby("method"):
            ax.scatter(g.expected_eo, g.realised_eo, s=9, alpha=0.35, label=method)
        ax.plot([0,1], [0,1], color="grey", linestyle="--", linewidth=0.7)
        ax.set(xlabel="Expected EO gap (eligible groups)", ylabel="Realised EO gap (same groups)")
        ax.legend(fontsize=6)
        fig.savefig(figdir / "eo_reliability.pdf")
        plt.close(fig)
    pareto = pareto_analysis(artifacts["trials"]) if not artifacts["trials"].empty else pd.DataFrame()
    if not pareto.empty:
        pareto.to_csv(figdir / "pareto_source.csv", index=False)
        scenarios = list(pareto.groupby(["alert_rate", "lambda"]))
        fig, axes = plt.subplots(len(scenarios), 1, figsize=(5, 3*len(scenarios)), squeeze=False, layout="constrained")
        for ax, ((ar, lam), g) in zip(axes[:,0], scenarios):
            ax.scatter(g.normalized_cost_increase, g.fairness_improvement, alpha=0.5, s=14)
            front = g[g.pareto_efficient].sort_values("normalized_cost_increase")
            ax.plot(front.normalized_cost_increase, front.fairness_improvement, color="black", marker="o", markersize=3)
            ax.set(title=f"Alert rate={ar:g}, lambda={lam:g}", xlabel="Normalised realised cost increase vs DeCCaF", ylabel="Routing fairness improvement")
        fig.savefig(figdir / "pareto.pdf")
        plt.close(fig)


def audit_manuscript(manuscript, out):
    """Inventory EVERY numeric token, with conservative claim matching.

    Main-table cell comparisons are unambiguous. Other claims are explicitly
    marked unresolved unless their full scenario/aggregation can be established.
    Specification constants are distinguished from empirical claims.
    """
    text = Path(manuscript).read_text()
    rows = []
    numerical = re.compile(r"(?<![A-Za-z])\d+(?:\.\d+)?")
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith("%"):
            continue
        for match in numerical.finditer(line):
            rows.append({"line": lineno, "manuscript_value": match.group(), "generated_value": None,
                         "match": "UNVERIFIED", "source_artifact": "", "context": line.strip(),
                         "reason": "No mapped experimental artifact; may be specification, citation year, identifier, or empirical claim"})
    summary_path = out / "processed/summary.csv"
    summary = pd.read_csv(summary_path) if summary_path.exists() and summary_path.stat().st_size > 1 else pd.DataFrame()
    manifest_path = out / "manifest.json"
    if manifest_path.exists() and json.loads(manifest_path.read_text())["config"].get("dataset_kind") != "baf":
        # A smoke test is not a reproduction and must never be compared as BAF.
        summary = pd.DataFrame()
    table = re.search(r"\\label\{tab:main_costs_merged\}(.*?)\\end\{table\*\}", text, re.S)
    main_rows = []
    if table:
        methods = ["FR", "OC", "Random", "OvA", "DeCCaF", "FairDefer-0.02", "FairDefer-0.05"]
        for rowtext in table.group(1).split(r"\\"):
            rowtext = rowtext.strip()
            match = re.search(r"(0\.\d+)\s*&\s*(0\.\d+)\s*&(.+)", rowtext, re.S)
            if not match:
                continue
            ar, lam = map(float, match.group(1,2))
            cells = match.group(3).split("&")
            for method, cell in zip(methods, cells):
                nums = re.findall(r"\d+\.\d+", cell)
                if not nums:
                    continue
                actual, status, source = None, "UNSUPPORTED: no generated BAF result", ""
                if not summary.empty:
                    found = summary[(summary.experiment == "main") & (summary.method == method)
                        & np.isclose(summary.alert_rate, ar) & np.isclose(summary["lambda"], lam)
                        & (summary.grouping == "age") & (summary.capacity_regime == "balanced")]
                    if len(found) == 1:
                        actual = float(found.iloc[0].cost_per100_mean)
                        source = str(summary_path)
                        status = "MATCH_AT_PRINTED_PRECISION" if round(actual, len(nums[0].split('.')[1])) == float(nums[0]) else "DISCREPANCY"
                        if not found.iloc[0].publication_complete:
                            status += "; INCOMPLETE_TRIALS"
                main_rows.append({"claim": f"main cost: ar={ar}, lambda={lam}, {method}",
                    "manuscript_value": nums[0], "manuscript_ci95_half": nums[1] if len(nums)>1 else None,
                    "generated_value": actual, "match": status, "source_artifact": source})
    audit_dir = out / "audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(audit_dir / "all_numeric_tokens.csv", index=False)
    pd.DataFrame(main_rows).to_csv(audit_dir / "main_claims.csv", index=False)
    lines = ["# Manuscript numerical audit", "", f"Source: `{manuscript}` (SHA256 `{digest(manuscript)}`).", "",
        "Every numeric token is inventoried in `all_numeric_tokens.csv`; unresolved tokens are not validated claims.",
        "Main-table cost means are mapped in `main_claims.csv`. CI values, narrative claims, and other tables require",
        "complete scenario-matched results before they can be certified. No match is inferred from numerical coincidence.", "",
        "| Manuscript claim | Manuscript value | Generated value | Match? | Source artifact |", "|---|---|---|---|---|"]
    for row in main_rows:
        lines.append(f"| {row['claim']} | {row['manuscript_value']} | {row['generated_value'] if row['generated_value'] is not None else 'Unavailable'} | {row['match']} | {row['source_artifact'] or 'None'} |")
    lines += ["", "## Other empirical claims", "", "The trade-off, group sensitivity, EO reliability, ablation and runtime tables,",
        "and the prose/abstract/conclusion interpreting those values, are unsupported until their corresponding experiments run.",
        "The manuscript does not identify a full scenario for every secondary table; those comparisons must not be forced.",
        "The corrected BAF protocol is 0–3 upstream / 4–5 downstream / 6 validation / 7 test. See `data/processed/data_audit.json`."]
    (audit_dir / "manuscript_audit.md").write_text("\n".join(lines) + "\n")


def report(out, manuscript, figures=True):
    out = Path(out)
    artifacts = collect(out)
    if not artifacts["trials"].empty:
        make_tables(out, artifacts)
        if figures:
            make_figures(out, artifacts)
    audit_manuscript(manuscript, out)
