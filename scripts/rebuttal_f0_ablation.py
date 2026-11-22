"""Rebuttal experiment: does the expected-EO constraint (F0) contribute beyond F1 and F2?

Isolated from the sealed study. Everything is written under
results/rebuttal_2026/f0_ablation/ (never under results/baf_corrected/).

Reuses, unchanged: routing.solve / Fairness, experiments.run_trial (case order,
grouping, batches, capacities, seeds, evaluation), the original config and the
frozen month-7 bundles (read-only).  No model is trained; if a frozen
``test_inputs.joblib`` bundle (or its provenance receipt) is missing the BAF run is
reported BLOCKED and nothing is substituted.

Sub-commands:
  check-inputs    locate / verify frozen bundles, write the BLOCKED/READY status
  run             run the BAF ablation (only when every bundle verifies)
  aggregate       build the result tables from raw trial output
  toy             run the pipeline on an explicit synthetic fixture (NOT evidence)
  saved-evidence  read-only paired summary of the policies already in the sealed run
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
from itertools import product
import json
import math
from pathlib import Path
import platform
import subprocess
import sys

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fairdefer.experiments import run_trial  # noqa: E402
from fairdefer.experts import capacities  # noqa: E402
from fairdefer.groups import protected_groups  # noqa: E402
from fairdefer.metrics import confidence_interval  # noqa: E402
from fairdefer.routing import Fairness  # noqa: E402
from fairdefer.utils import digest, environment, json_write, seed_for  # noqa: E402

EXPERIMENT = "f0_ablation"
OUT_DIR = ROOT / "results" / "rebuttal_2026" / "f0_ablation"
SEALED = ROOT / "results" / "baf_corrected"
CONFIG = ROOT / "configs" / "manuscript.yaml"
EO_TOL, DEF_TOL, CAP = 0.02, 0.02, 0.7
TOL = 1e-9
STATUSES = ("OPTIMAL", "FEASIBLE", "UNKNOWN", "INFEASIBLE")

# label -> method name used on disk (run_trial stores the name verbatim)
POLICY_NAMES = {"A": "A_DeCCaF", "B": "B_F0", "C": "C_F1", "D": "D_F1+F2",
                "E": "E_Full", "F": "F_F0+F1"}
ENABLED = {"A": (), "B": ("eo",), "C": ("deferral",), "D": ("deferral", "concentration"),
           "E": ("eo", "deferral", "concentration"), "F": ("eo", "deferral")}
FIELDS = ("eo", "deferral", "concentration", "cost")
METRICS = ("delta_eo", "realised_eo", "expected_eo", "delta_def", "deferral_rate",
           "cost_per100", "stream_cost_per100", "concentration_all_cases")
# (treatment, reference, role)
COMPARISONS = ([(m, "A", "vs DeCCaF") for m in "BCDEF"] + [(m, "D", "vs F1+F2") for m in "ABCEF"]
               + [("E", "D", "PRIMARY: F0 increment given F1+F2"),
                  ("F", "C", "F0 increment given F1 (no F2)"),
                  ("E", "F", "F2 increment given F0+F1")])


class Blocked(RuntimeError):
    pass


def load_cfg(path=CONFIG):
    return yaml.safe_load(Path(path).read_text())


def policies(cfg):
    """Policy table from the *original* Fairness config; only F0 tolerance is 0.02."""
    base = Fairness(**cfg["fairness"])
    none = replace(base, eo=None, deferral=None, concentration=None, cost=None)
    values = {"eo": EO_TOL, "deferral": DEF_TOL, "concentration": CAP}
    table = {k: replace(none, **{f: values[f] for f in on}) for k, on in ENABLED.items()}
    check_policies(table)
    return table


def check_policies(table):
    """Disabled constraints must really be None; enabled ones carry the declared value."""
    values = {"eo": EO_TOL, "deferral": DEF_TOL, "concentration": CAP}
    for label, fair in table.items():
        for f in FIELDS:
            want = values[f] if f in ENABLED[label] else None
            if getattr(fair, f) != want:
                raise AssertionError(f"policy {label}: {f}={getattr(fair, f)} expected {want}")


def regimes(cfg):
    return list(product(cfg["alert_rates"], cfg["lambdas"]))


def scenario_key(trial, ar, lam, experts):
    return f"t{trial:02d}_ar{ar}_l{lam}_j{experts}"


# ----------------------------------------------------------------------------- inputs
def candidate_roots():
    roots = [SEALED]
    roots += sorted(p / "results" / "baf_corrected" for p in ROOT.parent.glob("FairDefer*") if p != ROOT)
    return roots


def check_inputs(cfg, roots=None, regime_list=None, trials=None):
    """Read-only audit of bundles + receipts.  Returns a report (never raises)."""
    roots = roots if roots is not None else candidate_roots()
    regime_list = regime_list or regimes(cfg)
    trials = range(cfg["trials"]) if trials is None else trials
    report = {"searched": [], "usable_root": None}
    for root in roots:
        root = Path(root)
        entry = {"root": str(root), "exists": root.exists(), "frozen_json": (root / "frozen.json").exists(),
                 "expected": 0, "bundles_present": 0, "receipts_present": 0, "receipt_verified": 0,
                 "missing_examples": [], "problems": []}
        frozen = root / "frozen.json"
        for trial, (ar, lam) in product(trials, regime_list):
            key = scenario_key(trial, ar, lam, cfg["experts"])
            folder = root / "models" / key
            entry["expected"] += 1
            bundle, receipt = folder / "test_inputs.joblib", folder / "evaluation_receipt.json"
            entry["bundles_present"] += bundle.exists()
            entry["receipts_present"] += receipt.exists()
            if not bundle.exists() or not receipt.exists():
                if len(entry["missing_examples"]) < 3:
                    entry["missing_examples"].append(str(bundle))
                continue
            try:
                rec = json.loads(receipt.read_text())
                ok = rec["bundle_sha256"] == digest(bundle) and frozen.exists() \
                    and rec["frozen_sha256"] == digest(frozen)
            except Exception as error:  # noqa: BLE001 - report, don't crash the audit
                ok = False
                entry["problems"].append(f"{key}: {error}")
            entry["receipt_verified"] += bool(ok)
        report["searched"].append(entry)
        if entry["expected"] and entry["receipt_verified"] == entry["expected"] and report["usable_root"] is None:
            report["usable_root"] = str(root)
    report["ready"] = report["usable_root"] is not None
    return report


# ----------------------------------------------------------------------------- running
def f2_structure(bundle, cfg, regime, batch_size, grouping="age"):
    """Per batch: can F2 ever bind?  Count of group g to expert i <= h_i, so F2
    (<= floor(alpha*n_g)) is structurally redundant iff max_i h_i <= floor(alpha*min_g n_g)."""
    seed = bundle["seed"]
    n, w = bundle["fn"].shape
    group = protected_groups(bundle["X"], grouping, cfg["age_cutoff"], seed_for(seed, "groups"))
    order = np.random.default_rng(seed_for(seed, "batches")).permutation(n)
    rows = []
    for batch, start in enumerate(range(0, n, batch_size)):
        idx = order[start:start + batch_size]
        h = capacities(len(idx), w - 1, seed_for(seed, "capacity", batch, batch_size, regime), regime)
        sizes = np.bincount(group[idx], minlength=2)
        smallest = int(sizes[sizes > 0].min())
        cap = math.floor(CAP * smallest + TOL)
        rows.append({"trial_seed": seed, "batch": batch, "max_capacity": int(h.max()),
                     "smallest_group_n": smallest, "f2_cap_smallest_group": cap,
                     "f2_structurally_redundant": bool(h.max() <= cap)})
    return rows


def run_scenario(cfg, bundle, out, trial, ar, lam, table, batch_size, regime="balanced"):
    """Runs every policy through the original run_trial on one frozen bundle."""
    for label, fair in table.items():
        run_trial(cfg, bundle, out, EXPERIMENT, trial, ar, lam, "age", regime, batch_size,
                  POLICY_NAMES[label], fair)
    rows = [{"trial": trial, "alert_rate": ar, "lambda": lam, **r}
            for r in f2_structure(bundle, cfg, regime, batch_size)]
    pd.DataFrame(rows).to_csv(out / "raw" / EXPERIMENT / f"f2_structure_{bundle['key']}.csv", index=False)


def command_line():
    return "python " + " ".join([Path(sys.argv[0]).as_posix(), *sys.argv[1:]])


def run_baf(cfg, root, out, regime_list, trials):
    import joblib
    table = policies(cfg)
    (out / "raw" / EXPERIMENT).mkdir(parents=True, exist_ok=True)
    for trial, (ar, lam) in product(trials, regime_list):
        bundle = joblib.load(Path(root) / "models" / scenario_key(trial, ar, lam, cfg["experts"]) / "test_inputs.joblib")
        run_scenario(cfg, bundle, out, trial, ar, lam, table, cfg["batch_size"])


# ----------------------------------------------------------------------------- aggregation
def _status_counts(batches):
    counts = {s: 0 for s in STATUSES}
    other = 0
    for s in batches.get("solver_status", []):
        if s in counts:
            counts[s] += 1
        else:
            other += 1
    return counts, other


def load_trials(raw, experiment=EXPERIMENT):
    """One row per method x scenario with everything needed downstream (no imputation)."""
    rows, activity = [], []
    for folder in sorted(Path(raw).glob("*/")):
        trial_csv = folder / "trial.csv"
        if not trial_csv.exists():
            continue
        t = pd.read_csv(trial_csv).iloc[0].to_dict()
        batches = pd.read_csv(folder / "batches.csv") if (folder / "batches.csv").exists() else pd.DataFrame()
        counts, other = _status_counts(batches)
        row = {**t, **{f"n_{s.lower()}": c for s, c in counts.items()}, "n_other_status": other,
               "n_batches_logged": len(batches), "folder": folder.name}
        if "optimality_gap" in batches and len(batches):
            row["mean_batch_gap"] = float(batches.optimality_gap.mean())
        for g in (0, 1):
            row[f"deferral_rate_g{g}"] = np.nan
        if (folder / "assignments.parquet").exists():
            a = pd.read_parquet(folder / "assignments.parquet")
            for g in (0, 1):
                m = a.group == g
                row[f"deferral_rate_g{g}"] = float((a.worker[m] > 0).mean()) if m.any() else np.nan
            dev = []
            for _, b in a.groupby("batch"):
                overall = (b.worker > 0).mean()
                dev.append(max(abs((b.worker[b.group == g] > 0).mean() - overall) for g in b.group.unique()))
            row["max_def_deviation"] = float(np.mean(dev))
            row["frac_batches_def_gt_tol"] = float(np.mean([d > DEF_TOL + TOL for d in dev]))
        if len(batches) and "expected_eo" in batches:
            e = batches.expected_eo.to_numpy(float)
            row["frac_batches_expected_eo_gt_tol"] = float(np.nanmean(e > EO_TOL + TOL)) if np.isfinite(e).any() else np.nan
            row["frac_batches_expected_eo_tight"] = float(np.nanmean(np.abs(e - EO_TOL) <= 0.002)) if np.isfinite(e).any() else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


def _label(method):
    inverse = {v: k for k, v in POLICY_NAMES.items()}
    return inverse.get(method)


def summarise(trials, planned):
    """Per method x regime table.  `planned` = trials that should exist per regime."""
    out = []
    for (method, ar, lam), g in trials.groupby(["method", "alert_rate", "lambda"]):
        complete = g[g.complete.astype(bool)]
        row = {"policy": _label(method) or method, "method": method, "alert_rate": ar, "lambda": lam,
               "trials_planned": planned, "trials_started": len(g), "trials_complete": len(complete),
               "trials_incomplete_or_missing": planned - len(complete)}
        for m in METRICS + ("deferral_rate_g0", "deferral_rate_g1", "slack_eo", "slack_def", "solver_runtime"):
            if m in complete:
                ci = confidence_interval(complete[m].to_numpy(float))
                row[f"{m}_mean"], row[f"{m}_ci95_half"], row[f"{m}_n"] = ci["mean"], ci["ci95_half"], ci["n"]
        for s in STATUSES:
            row[f"batches_{s}"] = int(g[f"n_{s.lower()}"].sum())
        row["batches_other_status"] = int(g.n_other_status.sum())
        row["batches_logged"] = int(g.n_batches_logged.sum())
        row["max_optimality_gap"] = float(g.optimality_gap.max()) if g.optimality_gap.notna().any() else np.nan
        row["mean_batch_gap"] = float(g.mean_batch_gap.mean()) if "mean_batch_gap" in g and g.mean_batch_gap.notna().any() else np.nan
        row["total_solver_runtime_s"] = float(g.solver_runtime.sum())
        out.append(row)
    return pd.DataFrame(out).sort_values(["alert_rate", "lambda", "policy"]).reset_index(drop=True) if out else pd.DataFrame()


def paired(trials, planned, comparisons=COMPARISONS, metrics=METRICS):
    """Paired differences (treatment - reference) over trials complete under BOTH policies."""
    rows = []
    done = trials[trials.complete.astype(bool)]
    for (ar, lam), reg in done.groupby(["alert_rate", "lambda"]):
        for treat, ref, role in comparisons:
            a = reg[reg.method == POLICY_NAMES[treat]].set_index("trial")
            b = reg[reg.method == POLICY_NAMES[ref]].set_index("trial")
            common = a.index.intersection(b.index)
            for m in metrics:
                if m not in a or m not in b:
                    continue
                d = (a.loc[common, m] - b.loc[common, m]).to_numpy(float)
                ci = confidence_interval(d)
                lo = ci["mean"] - ci["ci95_half"] if ci["n"] > 1 else np.nan
                hi = ci["mean"] + ci["ci95_half"] if ci["n"] > 1 else np.nan
                rows.append({"comparison": f"{POLICY_NAMES[treat]} - {POLICY_NAMES[ref]}", "role": role,
                             "alert_rate": ar, "lambda": lam, "metric": m, "n_pairs": ci["n"],
                             "trials_planned": planned, "full_denominator": ci["n"] == planned,
                             "mean_diff": ci["mean"], "ci95_lo": lo, "ci95_hi": hi,
                             "ci_excludes_zero": bool(np.isfinite(lo) and (lo > 0 or hi < 0)),
                             "n_treatment_lower": int((d < 0).sum()), "n_treatment_higher": int((d > 0).sum()),
                             "ci_basis": "paired Student-t, complete cases only; descriptive, not a guarantee"})
    return pd.DataFrame(rows)


def assignment_change(raw, comparisons=(("E", "F"), ("D", "C"), ("E", "D"), ("B", "A"), ("C", "A"), ("F", "C"))):
    rows = []
    index = {}
    for folder in Path(raw).glob("*/"):
        p = folder / "assignments.parquet"
        t = folder / "trial.csv"
        if p.exists() and t.exists():
            r = pd.read_csv(t).iloc[0]
            index[(r.method, int(r.trial), r.alert_rate, r["lambda"])] = p
    scen = {(k[1], k[2], k[3]) for k in index}
    for treat, ref in comparisons:
        for trial, ar, lam in sorted(scen):
            pa, pb = index.get((POLICY_NAMES[treat], trial, ar, lam)), index.get((POLICY_NAMES[ref], trial, ar, lam))
            if pa is None or pb is None:
                continue
            a = pd.read_parquet(pa).set_index("case_id").worker
            b = pd.read_parquet(pb).set_index("case_id").worker
            common = a.index.intersection(b.index)
            rows.append({"treatment": treat, "reference": ref, "trial": trial, "alert_rate": ar,
                         "lambda": lam, "n_cases": len(common),
                         "frac_assignments_changed": float((a.loc[common] != b.loc[common]).mean())})
    return pd.DataFrame(rows)


def constraint_activity(trials, raw, planned):
    rows = []
    done = trials[trials.complete.astype(bool)]
    change = assignment_change(raw)
    f2 = pd.concat([pd.read_csv(p) for p in Path(raw).glob("f2_structure_*.csv")], ignore_index=True) \
        if list(Path(raw).glob("f2_structure_*.csv")) else pd.DataFrame()
    for (method, ar, lam), g in done.groupby(["method", "alert_rate", "lambda"]):
        label = _label(method)
        row = {"policy": label, "method": method, "alert_rate": ar, "lambda": lam, "trials_complete": len(g),
               "f0_enabled": label in "BEF", "f1_enabled": label in "CDEF", "f2_enabled": label in "DE"}
        for src, dst in (("expected_eo", "mean_expected_eo"), ("delta_eo", "mean_realised_eo_gap"),
                         ("slack_eo", "mean_slack_eo"), ("slack_def", "mean_slack_def"),
                         ("max_def_deviation", "mean_max_group_deferral_deviation"),
                         ("concentration_all_cases", "mean_max_expert_concentration"),
                         ("frac_batches_expected_eo_gt_tol", "frac_batches_expected_eo_gt_0.02"),
                         ("frac_batches_expected_eo_tight", "frac_batches_expected_eo_within_0.002_of_0.02"),
                         ("frac_batches_def_gt_tol", "frac_batches_deferral_deviation_gt_0.02")):
            row[dst] = float(g[src].mean()) if src in g else np.nan
        row["frac_trials_concentration_above_0.7"] = float((g.concentration_all_cases > CAP + TOL).mean())
        if len(f2):
            s = f2[(f2.alert_rate == ar) & (f2["lambda"] == lam)]
            row["f2_batches_structurally_redundant"] = int(s.f2_structurally_redundant.sum())
            row["f2_batches_total"] = len(s)
        c = change[(change.alert_rate == ar) & (change["lambda"] == lam) & (change.treatment == label)] if len(change) else change
        for ref, cc in (c.groupby("reference") if len(c) else []):
            row[f"frac_assignments_changed_vs_{ref}"] = float(cc.frac_assignments_changed.mean())
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["alert_rate", "lambda", "policy"]).reset_index(drop=True) if rows else pd.DataFrame()


# ----------------------------------------------------------------------------- reporting
def _fmt(x, nd=4):
    return "NA" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{nd}f}"


def write_outputs(out, trials, planned, status, label, cfg, inputs_report, extra_prov):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    raw = out / "raw" / EXPERIMENT
    results = summarise(trials, planned) if len(trials) else pd.DataFrame()
    comps = paired(trials, planned) if len(trials) else pd.DataFrame()
    act = constraint_activity(trials, raw, planned) if len(trials) else pd.DataFrame()
    results.to_csv(out / "f0_ablation_results.csv", index=False)
    comps.to_csv(out / "f0_paired_comparisons.csv", index=False)
    act.to_csv(out / "f0_constraint_activity.csv", index=False)
    (out / "f0_reviewer_report.md").write_text(report_markdown(status, label, results, comps, act, inputs_report, planned))
    solver_rows = [{"method": r.method, "trial": r.trial, "alert_rate": r.alert_rate, "lambda": r["lambda"],
                    "solver_json": str((raw / r.folder / "solver.json").relative_to(out))}
                   for _, r in trials.iterrows()] if len(trials) else []
    prov = {"status": status, "label": label, "command": command_line(),
            "git_commit": subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip(),
            "config": str(CONFIG.relative_to(ROOT)), "config_sha256": digest(CONFIG),
            "source_sha256": {p.name: digest(p) for p in sorted((ROOT / "src/fairdefer").glob("*.py"))},
            "script_sha256": digest(Path(__file__)), "environment": environment(), "python": platform.python_version(),
            "policies": {POLICY_NAMES[k]: asdict(v) for k, v in policies(cfg).items()},
            "root_seed": cfg["seed"], "solver": cfg["solver"], "trials_planned_per_regime": planned,
            "inputs": inputs_report, "solver_diagnostics": solver_rows, **extra_prov}
    json_write(out / "f0_provenance.json", prov)


def _row(df, label, ar, lam):
    r = df[(df.policy == label) & (df.alert_rate == ar) & (df["lambda"] == lam)]
    return r.iloc[0] if len(r) else None


def report_markdown(status, label, results, comps, act, inputs_report, planned):
    head = [f"# F0 ablation reviewer report ({label})", "", f"**Status: {status}**", ""]
    if status.startswith("BLOCKED"):
        lines = head + [
            "The scientific BAF run was **not executed**. The frozen model inputs required for a",
            "comparable ablation are not present in any local checkout, and the protocol forbids",
            "retraining or reconstructing full worker-probability matrices from selected-worker columns.",
            "", "## Missing artifacts", ""]
        for e in (inputs_report or {}).get("searched", []):
            lines.append(f"- `{e['root']}`: exists={e['exists']}, frozen.json={e['frozen_json']}, "
                         f"bundles {e['bundles_present']}/{e['expected']}, receipts {e['receipts_present']}/{e['expected']}"
                         f"; e.g. `{(e['missing_examples'] or ['-'])[0]}`")
        lines += ["", "Required per scenario: `models/<t##_ar*_l*_j25>/test_inputs.joblib` and "
                  "`evaluation_receipt.json` (150 scenarios = 25 trials x 6 regimes), plus `frozen.json`, "
                  "under `results/baf_corrected/` (git-ignored, never committed).", "",
                  "No answers to the five research questions are given here because none can be verified "
                  "from new runs. See `saved_evidence/` for what the sealed run alone can and cannot say.", ""]
        return "\n".join(lines)
    lines = head + (["> **TOY FIXTURE. Synthetic data; these numbers are not manuscript evidence.**", ""]
                    if label.startswith("TOY") else [])
    lines += ["## Realised EO gap, deferral gap, cost per 100 alerts (complete cases; mean ± 95% t half-width)", "",
              "| ar | lambda | policy | complete/planned | EO gap | deferral gap | cost/100 | OPT/FEAS/UNK/INF batches |",
              "|---|---|---|---|---|---|---|---|"]
    for _, r in results.iterrows():
        lines.append(f"| {r.alert_rate} | {r['lambda']} | {r.policy} | {r.trials_complete}/{r.trials_planned} | "
                     f"{_fmt(r.get('delta_eo_mean'))} ± {_fmt(r.get('delta_eo_ci95_half'))} | "
                     f"{_fmt(r.get('delta_def_mean'))} | {_fmt(r.get('cost_per100_mean'), 3)} ± {_fmt(r.get('cost_per100_ci95_half'), 3)} | "
                     f"{r.batches_OPTIMAL}/{r.batches_FEASIBLE}/{r.batches_UNKNOWN}/{r.batches_INFEASIBLE} |")
    lines += ["", "## Primary comparison: E_Full - D_F1+F2 (F0 increment given F1+F2)", "",
              "| ar | lambda | metric | pairs | diff | 95% CI | excludes 0 |", "|---|---|---|---|---|---|---|"]
    prim = comps[comps.role.str.startswith("PRIMARY") & comps.metric.isin(["delta_eo", "realised_eo", "cost_per100", "delta_def"])] if len(comps) else comps
    for _, r in prim.iterrows():
        lines.append(f"| {r.alert_rate} | {r['lambda']} | {r.metric} | {r.n_pairs}/{r.trials_planned} | "
                     f"{_fmt(r.mean_diff)} | [{_fmt(r.ci95_lo)}, {_fmt(r.ci95_hi)}] | {r.ci_excludes_zero} |")
    lines += ["", "## Mechanical evidence for the five questions", ""]
    if len(prim):
        eo = prim[prim.metric == "delta_eo"]
        cost = prim[prim.metric == "cost_per100"]
        lines += [f"1. F0 increment on realised EO gap (E-D): negative with CI excluding 0 in "
                  f"{int(((eo.mean_diff < 0) & eo.ci_excludes_zero).sum())}/{len(eo)} regimes; positive with CI excluding 0 in "
                  f"{int(((eo.mean_diff > 0) & eo.ci_excludes_zero).sum())}.",
                  f"2. See `f0_paired_comparisons.csv` rows `vs DeCCaF`: compare C (F1 only) with A and with E.",
                  f"3. Cost increment (E-D) positive with CI excluding 0 in "
                  f"{int(((cost.mean_diff > 0) & cost.ci_excludes_zero).sum())}/{len(cost)} regimes.",
                  "4. F2 redundancy and assignment changes: see `f0_constraint_activity.csv` "
                  "(`f2_batches_structurally_redundant`, `frac_assignments_changed_vs_*`, `frac_trials_concentration_above_0.7`).",
                  "5. Concerns: decide from the above together with solver-status counts; text below is not auto-generated."]
    lines += ["", "## Limitations", "",
              "- Paired CIs are over trials (independent model/expert/capacity/batch seeds on fixed month-7 data); they "
              "are descriptive of the policy difference, not statistical guarantees about future data.",
              "- Missing/incomplete trials are excluded pairwise, never imputed; check `trials_complete` and `n_pairs`.",
              "- Policies use soft constraints (original `soft: true`, rho=100); slack is reported in the activity table.",
              "- Differences between policies solved to FEASIBLE rather than OPTIMAL partly reflect solver search.", ""]
    return "\n".join(lines)


# ----------------------------------------------------------------------------- toy fixture
def toy_bundle(n=240, experts=6, seed=7, key="toy_t00"):
    """Explicit synthetic stand-in with group-dependent expert quality. NOT evidence."""
    rng = np.random.default_rng(seed)
    ids = np.arange(n) + 1000
    X = pd.DataFrame({"customer_age": rng.integers(20, 80, n), "income": rng.uniform(size=n)}, index=ids)
    older = (X.customer_age.to_numpy() >= 50).astype(float)
    p = np.clip(rng.beta(1.2, 6, n) + 0.1 * older, 0.01, 0.99)
    y = (rng.uniform(size=n) < p).astype(int)
    fn = np.clip(rng.uniform(0.05, 0.5, (n, experts + 1)) + 0.15 * older[:, None] * rng.uniform(size=(1, experts + 1)), 0, 1)
    fn[:, 0] = np.clip(0.45 + 0.2 * older, 0, 1)
    fp = np.clip(rng.uniform(0.01, 0.15, (n, experts + 1)), 0, 1)
    fp[:, 0] = 0.05
    u = rng.uniform(size=(n, experts + 1))
    decisions = np.where(y[:, None] == 1, (u > fn).astype(np.int8), (u < fp).astype(np.int8))
    return {"seed": seed, "key": key, "ids": ids, "X": X, "p": p, "fn": fn, "fp": fp,
            "rates_fn": fn.copy(), "rates_fp": fp.copy(), "y_eval": y, "decisions_eval": decisions,
            "threshold": 0.0, "total_test_n": n * 10, "unalerted_fn_eval": 0, "achieved_alert_rate": 0.1}


def run_toy(cfg, out, trials=3, batch_size=120, time_limit=20):
    cfg = {**cfg, "solver": {**cfg["solver"], "time_limit": time_limit}, "batch_size": batch_size}
    table = policies(cfg)
    (out / "raw" / EXPERIMENT).mkdir(parents=True, exist_ok=True)
    for trial in range(trials):
        bundle = toy_bundle(seed=seed_for(cfg["seed"], "toy", trial), key=f"toy_t{trial:02d}")
        run_scenario(cfg, bundle, out, trial, 0.15, 0.285, table, batch_size)
    return cfg


# ----------------------------------------------------------------------------- saved evidence
SAVED_MAP = {"main": {"DeCCaF": "A_DeCCaF", "FairDefer-0.02": "E_Full"},
             "ablation": {"Only Def": "C_F1"}}  # identical Fairness configs, same bundles/seeds


def saved_evidence(out, sealed=SEALED, planned=25):
    """Read-only: A, C and E were already solved in the sealed study with identical
    Fairness configs on the same frozen bundles.  Re-label and pair them."""
    frames = []
    for exp, mapping in SAVED_MAP.items():
        for path in sorted((Path(sealed) / "raw" / exp).glob("*/trial.csv")):
            r = pd.read_csv(path)
            name = r.method.iloc[0]
            if name in mapping and r.grouping.iloc[0] == "age" and r.capacity_regime.iloc[0] == "balanced":
                r["method"] = mapping[name]
                r["folder"] = path.parent.name
                r["source_experiment"] = exp
                frames.append(r)
    if not frames:
        raise Blocked("no sealed trial.csv found")
    trials = pd.concat(frames, ignore_index=True)
    trials["n_other_status"] = 0
    pairs = [(t, r, role) for t, r, role in COMPARISONS if {t, r} <= {"A", "C", "E"}]
    pairs.append(("E", "C", "F0+F2 increment over F1 (mixes F0 and F2; F2 alone ~ no effect in ablation)"))
    res = paired(trials, planned, pairs, ("delta_eo", "realised_eo", "expected_eo", "delta_def", "cost_per100", "deferral_rate"))
    out.mkdir(parents=True, exist_ok=True)
    res.to_csv(out / "saved_evidence_paired.csv", index=False)
    trials.groupby(["method", "alert_rate", "lambda"])[["delta_eo", "delta_def", "cost_per100", "complete"]].mean() \
        .reset_index().to_csv(out / "saved_evidence_means.csv", index=False)
    # pairing sanity: same trial seed for every method in a scenario
    seeds_ok = bool((trials.groupby(["trial", "alert_rate", "lambda"]).seed.nunique() == 1).all())
    json_write(out / "saved_evidence_provenance.json", {
        "note": "READ-ONLY re-use of sealed trials: A=main/DeCCaF, E=main/FairDefer-0.02 (eo.02,def.02,conc.7,soft), "
                "C=ablation/Only Def (def.02, soft). Not a new run. B, D, F were never solved. E-C mixes F0 and F2 effects.",
        "same_seed_within_scenario": seeds_ok,
        "source_files": {str(p.relative_to(sealed)): digest(p) for p in
                         (Path(sealed) / "raw" / e / f / "trial.csv" for e in SAVED_MAP for f in trials[trials.source_experiment == e].folder.unique())}})
    return res


def append_saved_summary(out):
    """Append the read-only sealed-evidence pairing (A, C, E) to the report, if produced."""
    path = Path(out) / "saved_evidence" / "saved_evidence_paired.csv"
    if not path.exists():
        return
    d = pd.read_csv(path)
    lines = ["", "## What the sealed run alone shows (read-only re-use of A, C, E; NOT the requested ablation)", "",
             "A = sealed `main/DeCCaF`, C = sealed `ablation/Only Def`, E = sealed `main/FairDefer-0.02` "
             "(identical `Fairness` configs, same frozen bundles/seeds, 25 paired trials per regime). B, D and F were "
             "never solved, so **the primary E-vs-D comparison is not available**. E-C changes F0 and F2 together.", "",
             "| comparison | metric | regimes with CI<0 | regimes with CI>0 | range of mean diff |", "|---|---|---|---|---|"]
    for cmp_, g in d[d.metric.isin(["delta_eo", "cost_per100"])].groupby(["comparison", "metric"]):
        lo = int(((g.ci95_hi < 0)).sum())
        hi = int(((g.ci95_lo > 0)).sum())
        lines.append(f"| {cmp_[0]} | {cmp_[1]} | {lo}/{len(g)} | {hi}/{len(g)} | "
                     f"{g.mean_diff.min():.4f} to {g.mean_diff.max():.4f} |")
    lines += ["", "Per-regime values: `saved_evidence/saved_evidence_paired.csv`. Cost is per 100 alerts. "
              "Paired CIs are descriptive over 25 trials, not guarantees.", ""]
    with open(Path(out) / "f0_reviewer_report.md", "a") as f:
        f.write("\n".join(lines))


# ----------------------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check-inputs", "run", "aggregate", "toy", "saved-evidence"])
    ap.add_argument("--out", default=str(OUT_DIR))
    ap.add_argument("--frozen-root", default=None, help="extra results root containing models/")
    ap.add_argument("--regimes", default=None, help="subset 'ar:lambda,...' (pilot only; denominator is then reported)")
    ap.add_argument("--trials", type=int, default=None)
    args = ap.parse_args(argv)
    cfg = load_cfg()
    out = Path(args.out).resolve()
    if SEALED.resolve() in (out, *out.parents) or out == ROOT:
        raise SystemExit("refusing to write into the sealed study or repo root")
    regime_list = regimes(cfg)
    if args.regimes:
        regime_list = [tuple(map(float, r.split(":"))) for r in args.regimes.split(",")]
    n_trials = args.trials or cfg["trials"]
    roots = ([Path(args.frozen_root)] if args.frozen_root else []) + candidate_roots()

    if args.command == "toy":
        toy_out = out / "toy_fixture"
        run_toy(cfg, toy_out)
        trials = load_trials(toy_out / "raw" / EXPERIMENT)
        write_outputs(toy_out, trials, 3, "TOY FIXTURE - not scientific evidence", "TOY FIXTURE", cfg,
                      None, {"fixture": "synthetic; see toy_bundle()"})
        print(f"toy outputs in {toy_out}")
        return
    if args.command == "saved-evidence":
        print(saved_evidence(out / "saved_evidence").round(4).to_string())
        return
    report = check_inputs(cfg, roots, regime_list, range(n_trials))
    if args.command == "check-inputs":
        subset = bool(args.regimes or args.trials)
        status = "READY" if report["ready"] else "BLOCKED: frozen test_inputs bundles unavailable"
        write_outputs(out, pd.DataFrame(), n_trials, status, "BAF" + (" (subset)" if subset else ""), cfg, report, {})
        append_saved_summary(out)
        print(status)
        return
    if args.command == "run":
        if not report["ready"]:
            raise Blocked("frozen inputs unavailable: " + json.dumps(
                [{k: e[k] for k in ("root", "bundles_present", "receipts_present", "expected")} for e in report["searched"]]))
        run_baf(cfg, report["usable_root"], out, regime_list, range(n_trials))
    raw = out / "raw" / EXPERIMENT
    trials = load_trials(raw)
    full = len(regime_list) == len(regimes(cfg)) and n_trials == cfg["trials"]
    write_outputs(out, trials, n_trials, "COMPLETE" if full else "PILOT (subset of regimes/trials)", "BAF", cfg, report,
                  {"regimes_run": regime_list})


if __name__ == "__main__":
    main()
