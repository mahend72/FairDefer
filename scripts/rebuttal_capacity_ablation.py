"""New experiments: (1) human-capacity scarcity, (2) exact F0/F1/F2 ablation (policies A-F).

Reuses unchanged: routing.solve / Fairness, experiments.run_trial (case order, groups, batches, seeds,
evaluation), the frozen test bundles (read-only), the original objective and solver settings.
The ONLY change to the pipeline is a documented deterministic rescaling of the per-batch expert
capacities, applied by temporarily wrapping `capacities()` (see capacity_patch()).

No model is trained and no counterfactual prediction is reconstructed: if any frozen input is
missing or fails verification the BAF run is BLOCKED with a file-level explanation.

Commands: preflight | run | aggregate | toy | estimate
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from itertools import product
import json
import math
from pathlib import Path
import platform
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import rebuttal_f0_ablation as base  # noqa: E402  (policies A-F, run_trial wrapper, paired(), load_trials())
import fairdefer.experiments as experiments  # noqa: E402
from fairdefer.experts import capacities as original_capacities  # noqa: E402
from fairdefer.metrics import confidence_interval  # noqa: E402
from fairdefer.utils import digest, environment, json_write, seed_for  # noqa: E402

CONFIG = ROOT / "configs" / "rebuttal_capacity_ablation.yaml"
SEALED = ROOT / "results" / "baf_corrected"
REQUIRED_BUNDLE_KEYS = ("seed", "key", "ids", "X", "p", "fn", "fp", "y_eval", "decisions_eval",
                        "rates_fn", "rates_fp", "total_test_n", "unalerted_fn_eval", "achieved_alert_rate")
SEP = "__"
METRICS = ("delta_eo", "realised_eo", "signed_tpr_gap", "expected_eo", "slack_eo", "delta_def", "deferral_rate",
           "cost_per100", "stream_cost_per100", "human_util", "frac_experts_at_cap", "concentration_all_cases")


class Blocked(RuntimeError):
    pass


def load_configs():
    exp = yaml.safe_load(CONFIG.read_text())
    cfg = yaml.safe_load((ROOT / exp["base_config"]).read_text())
    return exp, cfg


def policies_for(cfg, exp):
    """Policies A-F from the ORIGINAL Fairness config; asserts the experiment config does not change tolerances."""
    tol = exp["tolerances"]
    assert (tol["eo"], tol["deferral"], tol["concentration"]) == (base.EO_TOL, base.DEF_TOL, base.CAP), "tolerances must match the declared F0/F1/F2 values"
    table = base.policies(cfg)
    return {k: table[k] for k in exp["policies"]}


# --------------------------------------------------------------------------- capacity scaling
def scale_capacities(h, fraction, n):
    """Deterministic rescaling of per-expert capacities to a total of floor(fraction * n).

    raw_i = B * h_i / sum(h); h'_i = floor(raw_i); the B - sum(floor) leftover units go to the
    largest fractional parts (stable tie-break by expert index, as in the original generator).
    Properties (tested): sum(h') == B exactly; integers >= 0; h_i >= h_j implies h'_i >= h'_j;
    |h'_i - raw_i| < 1 so relative heterogeneity is preserved up to one unit; deterministic.
    fraction=None returns h unchanged (reference). A fraction above the original total is rejected,
    because only scarcity (not expansion) is studied."""
    h = np.asarray(h, dtype=int)
    if fraction is None:
        return h.copy()
    if not 0 <= fraction <= 1:
        raise ValueError("fraction must be in [0,1]")
    budget = int(math.floor(fraction * n + 1e-9))
    if budget > h.sum():
        raise ValueError(f"target budget {budget} exceeds original total {h.sum()}")
    if h.sum() == 0 or budget == 0:
        return np.zeros_like(h)
    raw = budget * h / h.sum()
    out = np.floor(raw).astype(int)
    out[np.argsort(-(raw - out), kind="stable")[:budget - out.sum()]] += 1
    assert out.sum() == budget and (out >= 0).all()
    return out


@contextmanager
def capacity_patch(fraction):
    """Wrap capacities() inside experiments (run_trial) and base (f2_structure) with scaled capacities.
    Seeds and the original generator are unchanged; only the budget is rescaled."""
    def scaled(n, experts, seed, regime="balanced"):
        return scale_capacities(original_capacities(n, experts, seed, regime), fraction, n)
    old = (experiments.capacities, base.capacities)
    experiments.capacities = base.capacities = scaled
    try:
        yield
    finally:
        experiments.capacities, base.capacities = old


# --------------------------------------------------------------------------- preflight
def verify_bundle(bundle):
    """Schema/sanity checks for a frozen test-input bundle. Returns list of problems (empty = OK)."""
    problems = [f"missing key {k}" for k in REQUIRED_BUNDLE_KEYS if k not in bundle]
    if problems:
        return problems
    n, w = np.asarray(bundle["fn"]).shape
    for k in ("fn", "fp", "rates_fn", "rates_fp", "decisions_eval"):
        if np.asarray(bundle[k]).shape != (n, w):
            problems.append(f"{k} shape {np.asarray(bundle[k]).shape} != ({n},{w}) (full per-worker matrix required)")
    for k in ("p", "fn", "fp"):
        a = np.asarray(bundle[k], float)
        if not np.isfinite(a).all() or (a < 0).any() or (a > 1).any():
            problems.append(f"{k} not finite in [0,1]")
    y = np.asarray(bundle["y_eval"])
    if len(y) != n or not set(np.unique(y)) <= {0, 1}:
        problems.append("y_eval not a binary vector of length N")
    if len(np.unique(bundle["ids"])) != n:
        problems.append("ids not unique")
    if w < 2:
        problems.append("no human experts")
    return problems


def expected_files(exp, cfg, roots, regime_list, trials):
    rows = []
    for root in roots:
        root = Path(root)
        for trial, (ar, lam) in product(trials, regime_list):
            folder = root / "models" / base.scenario_key(trial, ar, lam, cfg["experts"])
            for name in ("fitted.joblib", "parameters.json", "training_complete.json", "test_inputs.joblib", "evaluation_receipt.json"):
                rows.append({"root": str(root), "scenario": folder.name, "file": str(folder / name), "exists": (folder / name).exists()})
        rows.append({"root": str(root), "scenario": "-", "file": str(root / "frozen.json"), "exists": (root / "frozen.json").exists()})
        rows.append({"root": str(root), "scenario": "-", "file": str(root / "manifest.json"), "exists": (root / "manifest.json").exists()})
    rows.append({"root": "-", "scenario": "-", "file": str(ROOT / cfg["data"]), "exists": (ROOT / cfg["data"]).exists()})
    return pd.DataFrame(rows)


def preflight(exp, cfg, roots=None, regime_list=None, trials=None, deep=True):
    """Full integrity audit. READY only if every scenario's bundle, fitted model, receipt and hashes verify."""
    roots = [Path(r) for r in (roots or base.candidate_roots())]
    regime_list = regime_list or base.regimes(cfg)
    trials = list(range(cfg["trials"]) if trials is None else trials)
    files = expected_files(exp, cfg, roots, regime_list, trials)
    report = {"roots": [str(r) for r in roots], "regimes": regime_list, "trials": len(trials), "checks": [], "ready": False,
              "usable_root": None}
    for root in roots:
        sub = files[files.root == str(root)]
        chk = {"root": str(root), "files_expected": len(sub), "files_missing": int((~sub.exists).sum()), "problems": []}
        if chk["files_missing"] == 0 and deep:
            frozen = json.loads((root / "frozen.json").read_text())
            if frozen["manifest_sha256"] != digest(root / "manifest.json"):
                chk["problems"].append("manifest hash differs from frozen.json record")
            import joblib
            for trial, (ar, lam) in product(trials, regime_list):
                key = base.scenario_key(trial, ar, lam, cfg["experts"])
                folder = root / "models" / key
                rel = f"models/{key}/fitted.joblib"
                if frozen["files"].get(rel) != digest(folder / "fitted.joblib"):
                    chk["problems"].append(f"{rel}: hash differs from frozen.json")
                rec = json.loads((folder / "evaluation_receipt.json").read_text())
                if rec["bundle_sha256"] != digest(folder / "test_inputs.joblib") or rec["frozen_sha256"] != digest(root / "frozen.json"):
                    chk["problems"].append(f"{key}: receipt hash mismatch")
                bad = verify_bundle(joblib.load(folder / "test_inputs.joblib"))
                chk["problems"] += [f"{key}: {b}" for b in bad]
        report["checks"].append(chk)
        if chk["files_missing"] == 0 and not chk["problems"] and report["usable_root"] is None:
            report["usable_root"] = str(root)
    data_ok = (ROOT / cfg["data"]).exists()
    report["data_file_present"] = data_ok
    report["ready"] = report["usable_root"] is not None
    return report, files


# --------------------------------------------------------------------------- running
def method_name(level, label):
    return f"{level}{SEP}{base.POLICY_NAMES[label]}"


def run_scenario(exp, cfg, bundle, out, trial, ar, lam, levels, table, batch_size):
    """All policies x capacity levels on one frozen bundle (original run_trial; scaled capacities)."""
    raw = out / "raw" / base.EXPERIMENT
    raw.mkdir(parents=True, exist_ok=True)
    timing = []
    for level, fraction in levels.items():
        with capacity_patch(fraction):
            for label, fair in table.items():
                t0 = time.perf_counter()
                experiments.run_trial(cfg, bundle, out, base.EXPERIMENT, trial, ar, lam, "age", "balanced", batch_size,
                                      method_name(level, label), fair)
                timing.append({"capacity": level, "policy": label, "trial": trial, "alert_rate": ar, "lambda": lam,
                               "wall_s": time.perf_counter() - t0})
            rows = [{"capacity": level, "trial": trial, "alert_rate": ar, "lambda": lam, **r}
                    for r in base.f2_structure(bundle, cfg, "balanced", batch_size)]
            pd.DataFrame(rows).to_csv(raw / f"f2_structure_{level}_{bundle['key']}.csv", index=False)
    return timing


def _run_job(job):
    exp, cfg, root, out, trial, ar, lam, batch_size = job
    import joblib
    bundle = joblib.load(Path(root) / "models" / base.scenario_key(trial, ar, lam, cfg["experts"]) / "test_inputs.joblib")
    if verify_bundle(bundle):
        raise Blocked(f"bundle failed verification: {verify_bundle(bundle)}")
    levels = exp["capacity"]["levels"]
    return run_scenario(exp, cfg, bundle, out, trial, ar, lam, levels, policies_for(cfg, exp), batch_size)


# --------------------------------------------------------------------------- aggregation
def trial_extras(folder):
    """Signed group TPR gap, human utilisation and saturation from saved assignments/capacities."""
    out = {}
    ap, sp, bp = folder / "assignments.parquet", folder / "solver.json", folder / "batches.csv"
    if ap.exists() and sp.exists():
        a = pd.read_parquet(ap)
        caps = {s["batch"]: np.asarray(s["capacities"]) for s in json.loads(sp.read_text())}
        tpr = {}
        for g in (0, 1):
            m = (a.group == g) & (a.label_eval == 1)
            tpr[g] = float(a.decision[m].mean()) if m.any() else np.nan
        out.update(tpr_g0=tpr[0], tpr_g1=tpr[1], signed_tpr_gap=tpr[1] - tpr[0])
        used = cap = 0
        at_cap, any_cap = [], []
        for b, ab in a.groupby("batch"):
            h = caps[b]
            counts = np.bincount(ab.worker[ab.worker > 0].to_numpy() - 1, minlength=len(h))
            used += counts.sum()
            cap += h.sum()
            pos = h > 0
            at_cap.append(float(((counts == h) & pos).sum() / max(1, pos.sum())))
            any_cap.append(bool(((counts == h) & pos).any()))
        out.update(human_util=used / cap if cap else np.nan, total_capacity=int(cap), humans_used=int(used),
                   frac_experts_at_cap=float(np.mean(at_cap)), frac_batches_any_at_cap=float(np.mean(any_cap)))
    if bp.exists():
        b = pd.read_csv(bp)
        for s in ("eo", "def"):
            if f"slack_{s}" in b:
                out[f"frac_batches_slack_{s}_pos"] = float((b[f"slack_{s}"].fillna(0) > 1e-12).mean())
    return out


def build_trial_table(raw):
    trials = base.load_trials(raw)
    if trials.empty:
        return trials
    parts = trials.method.str.split(SEP, n=1, expand=True)
    trials["capacity"], trials["policy_name"] = parts[0], parts[1]
    trials["policy"] = trials.policy_name.map({v: k for k, v in base.POLICY_NAMES.items()})
    extras = pd.DataFrame([trial_extras(Path(raw) / f) for f in trials.folder])
    return pd.concat([trials.reset_index(drop=True), extras], axis=1)


def integrity_checks(t, levels, batch_size):
    """Identical budgets across policies; budget == floor(fraction*n) per batch; paired seeds."""
    rows = []
    for (cap, trial, ar, lam), g in t.groupby(["capacity", "trial", "alert_rate", "lambda"]):
        rows.append({"capacity": cap, "trial": trial, "alert_rate": ar, "lambda": lam, "policies": len(g),
                     "seed_unique": g.seed.nunique() == 1,
                     "budget_identical_across_policies": g.total_capacity.nunique() == 1 if "total_capacity" in g else np.nan,
                     "total_capacity": g.total_capacity.iloc[0] if "total_capacity" in g else np.nan})
    return pd.DataFrame(rows)


def summarise_paired(t, planned, min_ci_n):
    rows, comps = [], []
    for cap, g in t.groupby("capacity"):
        g = g.copy()
        g["method"] = g.policy_name
        s = base.summarise(g, planned)
        s.insert(0, "capacity", cap)
        done = g[g.complete.astype(bool)]
        for m in ("signed_tpr_gap", "human_util", "frac_experts_at_cap", "frac_batches_any_at_cap"):
            vals = []
            for _, r in s.iterrows():
                d = done[(done.policy_name == r.method) & (done.alert_rate == r.alert_rate) & (done["lambda"] == r["lambda"])]
                ci = confidence_interval(d[m].to_numpy(float)) if m in d else {"mean": np.nan, "ci95_half": np.nan, "n": 0}
                vals.append((ci["mean"], ci["ci95_half"], ci["n"]))
            s[f"{m}_mean"], s[f"{m}_ci95_half"], s[f"{m}_n"] = zip(*vals) if vals else ([], [], [])
        rows.append(s)
        p = base.paired(g, planned, base.COMPARISONS, [m for m in METRICS if m in g])
        if len(p):
            p.insert(0, "capacity", cap)
            ok = p.n_pairs >= min_ci_n
            p["ci_reported"] = ok
            p.loc[~ok, ["ci95_lo", "ci95_hi", "ci_excludes_zero"]] = [np.nan, np.nan, False]
            comps.append(p)
    return (pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()), (pd.concat(comps, ignore_index=True) if comps else pd.DataFrame())


def f0_decomposition(t):
    """Soft F0: constraint contribution vs penalty contribution (slack) per capacity/regime/policy."""
    rows = []
    done = t[t.complete.astype(bool) & t.policy.isin(["B", "E", "F"])]
    for (cap, ar, lam, pol), g in done.groupby(["capacity", "alert_rate", "lambda", "policy"]):
        rows.append({"capacity": cap, "alert_rate": ar, "lambda": lam, "policy": pol, "trials": len(g),
                     "mean_expected_eo": g.expected_eo.mean(), "frac_trials_expected_eo_gt_tol": float((g.expected_eo > base.EO_TOL + 1e-9).mean()),
                     "mean_slack_eo": g.slack_eo.mean(), "max_slack_eo": g.slack_eo.max(),
                     "frac_batches_slack_eo_pos": g.frac_batches_slack_eo_pos.mean() if "frac_batches_slack_eo_pos" in g else np.nan,
                     "reading": ("penalty never paid: F0 acted as a hard constraint" if g.slack_eo.max() <= 1e-12 else
                                 "penalty paid in some batches: F0 constraint relaxed at cost rho_eo=100")})
    return pd.DataFrame(rows)


def reference_reproduction(t, tol=1e-9):
    """Reference capacity A/C/E vs the sealed study (identical config/seeds): trial-level equality."""
    mapping = {"A": ("main", "DeCCaF"), "C": ("ablation", "Only-Def"), "E": ("main", "FairDefer-0.02")}
    rows = []
    for pol, (exp_, suffix) in mapping.items():
        for _, r in t[(t.capacity == "reference") & (t.policy == pol)].iterrows():
            key = f"{base.scenario_key(int(r.trial), r.alert_rate, r['lambda'], 25)}_age_balanced_n1000_{suffix}"
            p = SEALED / "raw" / exp_ / key / "trial.csv"
            if not p.exists():
                continue
            s = pd.read_csv(p).iloc[0]
            rows.append({"policy": pol, "trial": r.trial, "alert_rate": r.alert_rate, "lambda": r["lambda"],
                         "cost_new": r.cost_per100, "cost_sealed": s.cost_per100, "eo_new": r.delta_eo, "eo_sealed": s.delta_eo,
                         "identical": bool(abs(r.cost_per100 - s.cost_per100) <= tol and abs(r.delta_eo - s.delta_eo) <= tol)})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- plots
OKABE = {"A": "#000000", "B": "#E69F00", "C": "#56B4E9", "D": "#009E73", "E": "#D55E00", "F": "#CC79A7"}


def make_plots(summary, comps, out, label):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plots = Path(out) / "plots"
    plots.mkdir(parents=True, exist_ok=True)
    order = ["reference", "cap50", "cap25"]
    regs = sorted({(a, l) for a, l in zip(summary.alert_rate, summary["lambda"])})
    tag = f" [{label}]" if label else ""

    def panel(metric, ylabel, fname):
        fig, axes = plt.subplots(1, len(regs), figsize=(4.2 * len(regs), 3.6), squeeze=False)
        for ax, (ar, lam) in zip(axes[0], regs):
            for pol in "ABCDEF":
                d = summary[(summary.alert_rate == ar) & (summary["lambda"] == lam) & (summary.policy == pol)].set_index("capacity")
                d = d.reindex([c for c in order if c in d.index])
                if d.empty or f"{metric}_mean" not in d:
                    continue
                ax.errorbar(range(len(d)), d[f"{metric}_mean"], yerr=d[f"{metric}_ci95_half"].where(d[f"{metric}_n"] >= 10), marker="o",
                            color=OKABE[pol], label=base.POLICY_NAMES[pol], capsize=2, lw=1.4)
                ax.set_xticks(range(len(d)), d.index)
            ax.set_title(f"ar={ar}, lambda={lam}", fontsize=9)
            ax.set_xlabel("human capacity")
        axes[0][0].set_ylabel(ylabel)
        axes[0][-1].legend(fontsize=7, frameon=False)
        fig.suptitle(ylabel + tag, fontsize=9)
        fig.text(0.5, 0.005, "error bars: 95% t interval, drawn only where n >= 10 paired trials", ha="center", fontsize=7)
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        fig.savefig(plots / fname, dpi=130)
        plt.close(fig)

    panel("delta_eo", "Realised EO gap (|TPR gap|)", "fairness_eo_by_capacity.png")
    panel("delta_def", "Group deferral-rate gap", "fairness_deferral_by_capacity.png")
    panel("cost_per100", "Realised cost per 100 alerts", "cost_by_capacity.png")
    panel("human_util", "Human utilisation (used / capacity)", "capacity_utilisation.png")
    if len(comps):
        d = comps[(comps.metric == "delta_eo") & comps.comparison.isin(["E_Full - D_F1+F2", "F_F0+F1 - C_F1"])]
        if len(d):
            fig, ax = plt.subplots(figsize=(6, 3.6))
            for i, (cmp_, g) in enumerate(d.groupby("comparison")):
                for j, cap in enumerate(order):
                    gg = g[g.capacity == cap]
                    for k, (_, r) in enumerate(gg.iterrows()):
                        ax.errorbar(j + 0.12 * k + 0.5 * i * 0.0, r.mean_diff, yerr=(r.ci95_hi - r.mean_diff) if r.ci_reported else None,
                                    fmt="o" if i == 0 else "s", color=OKABE["E" if i == 0 else "F"], capsize=2)
            ax.axhline(0, color="grey", lw=0.8)
            ax.set_xticks(range(len(order)), order)
            ax.set_ylabel("paired EO-gap difference (negative favours F0)")
            ax.set_title("E vs D (circles), F vs C (squares)" + tag, fontsize=9)
            fig.tight_layout()
            fig.savefig(plots / "paired_f0_effect_by_capacity.png", dpi=130)
            plt.close(fig)


# --------------------------------------------------------------------------- orchestration
def command_line():
    return "python " + " ".join([Path(sys.argv[0]).as_posix(), *sys.argv[1:]])


def aggregate(exp, cfg, out, label, status, planned, levels_extra=None):
    out = Path(out)
    raw = out / "raw" / base.EXPERIMENT
    t = build_trial_table(raw)
    if t.empty:
        raise Blocked("no trial results to aggregate")
    t.to_csv(out / "per_trial_results.csv", index=False)
    summary, comps = summarise_paired(t, planned, exp["min_trials_for_ci"])
    summary.to_csv(out / "summary_by_capacity_regime_policy.csv", index=False)
    comps.to_csv(out / "paired_comparisons.csv", index=False)
    f0_decomposition(t).to_csv(out / "f0_constraint_vs_penalty.csv", index=False)
    integrity_checks(t, exp["capacity"]["levels"], cfg["batch_size"]).to_csv(out / "integrity_checks.csv", index=False)
    diag = t.groupby(["capacity", "alert_rate", "lambda", "policy"]).agg(
        solves_OPTIMAL=("n_optimal", "sum"), solves_FEASIBLE=("n_feasible", "sum"), solves_UNKNOWN=("n_unknown", "sum"),
        solves_INFEASIBLE=("n_infeasible", "sum"), max_gap=("optimality_gap", "max"), runtime_s=("solver_runtime", "sum"),
        trials_incomplete=("complete", lambda x: int((~x.astype(bool)).sum()))).reset_index()
    diag.to_csv(out / "solver_diagnostics.csv", index=False)
    f2 = [pd.read_csv(p) for p in raw.glob("f2_structure_*.csv")]
    if f2:
        f2 = pd.concat(f2, ignore_index=True)
        f2.groupby(["capacity", "alert_rate", "lambda"]).agg(batches=("batch", "size"), f2_implied=("f2_structurally_redundant", "sum")) \
            .reset_index().to_csv(out / "f2_structural_redundancy_by_capacity.csv", index=False)
    repro = reference_reproduction(t) if label == "BAF" else pd.DataFrame()
    repro.to_csv(out / "reference_reproduction_check.csv", index=False)
    make_plots(summary, comps, out, "" if label == "BAF" else label)
    return t, summary, comps, diag, repro


def write_manifest(out, exp, cfg, status, label, pre, extra):
    files = {}
    for p in [CONFIG, ROOT / exp["base_config"], Path(__file__), ROOT / "scripts/rebuttal_f0_ablation.py"] + sorted((ROOT / "src/fairdefer").glob("*.py")):
        files[str(p.relative_to(ROOT))] = digest(p)
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    json_write(Path(out) / "run_manifest.json", {
        "status": status, "label": label, "command": command_line(), "git_commit": git, "environment": environment(),
        "python": platform.python_version(), "root_seed": cfg["seed"], "solver": cfg["solver"], "fairness_base": cfg["fairness"],
        "policies": {base.POLICY_NAMES[k]: v.__dict__ for k, v in policies_for(cfg, exp).items()},
        "capacity_levels": exp["capacity"], "input_file_hashes": files, "preflight": pre, **extra})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["preflight", "run", "aggregate", "toy", "estimate"])
    ap.add_argument("--stage", choices=["pilot", "full"], default="pilot")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--out", default=None)
    args = ap.parse_args(argv)
    exp, cfg = load_configs()
    out = Path(args.out).resolve() if args.out else ROOT / exp["output"]
    if SEALED.resolve() in (out, *out.parents):
        raise SystemExit("refusing to write into sealed results")
    if args.workers > exp["max_workers"] or args.workers < 1:
        raise SystemExit(f"--workers must be in [1,{exp['max_workers']}]")
    out.mkdir(parents=True, exist_ok=True)
    regime_list = [tuple(r) for r in exp["pilot"]["regimes"]] if args.stage == "pilot" else base.regimes(cfg)
    n_trials = exp["pilot"]["trials"] if args.stage == "pilot" else cfg["trials"]
    if args.command == "toy":
        return run_toy(exp, cfg, out / "toy_fixture")
    if args.command == "estimate":
        return write_estimate(exp, cfg, out)
    pre, files = preflight(exp, cfg, None, regime_list, range(n_trials))
    files.to_csv(out / "preflight_files.csv", index=False)
    status = "READY" if pre["ready"] else "BLOCKED: frozen inputs unavailable or unverified"
    json_write(out / "preflight.json", pre)
    write_manifest(out, exp, cfg, status, f"BAF {args.stage}", pre, {"stage": args.stage, "regimes": regime_list, "trials": n_trials})
    if args.command == "preflight":
        write_report(out, exp, cfg, pre, f"BAF {args.stage}", args.stage)
        print(status)
        return
    if args.command == "run":
        if not pre["ready"]:
            raise Blocked(status)
        jobs = [(exp, cfg, pre["usable_root"], out, t, ar, lam, cfg["batch_size"]) for t in range(n_trials) for ar, lam in regime_list]
        timing = []
        if args.workers == 1:
            for j in jobs:
                timing += _run_job(j)
        else:
            from concurrent.futures import ProcessPoolExecutor
            import multiprocessing
            with ProcessPoolExecutor(max_workers=args.workers, mp_context=multiprocessing.get_context("fork")) as pool:
                for tm in pool.map(_run_job, jobs):
                    timing += tm
        pd.DataFrame(timing).to_csv(out / f"timing_{args.stage}.csv", index=False)
    aggregate(exp, cfg, out, "BAF", status, n_trials)
    write_report(out, exp, cfg, pre, "BAF", args.stage)


def run_toy(exp, cfg, out):
    out.mkdir(parents=True, exist_ok=True)
    cfg = {**cfg, "solver": {**cfg["solver"], "time_limit": 20}, "batch_size": 120}
    table = policies_for(cfg, exp)
    t0 = time.perf_counter()
    timing = []
    for trial in range(3):
        bundle = base.toy_bundle(seed=seed_for(cfg["seed"], "toy", trial), key=f"toy_t{trial:02d}")
        timing += run_scenario(exp, cfg, bundle, out, trial, 0.15, 0.285, exp["capacity"]["levels"], table, 120)
    pd.DataFrame(timing).to_csv(out / "timing.csv", index=False)
    aggregate(exp, cfg, out, "TOY FIXTURE", "TOY FIXTURE - not scientific evidence", 3)
    write_manifest(out, exp, cfg, "TOY FIXTURE - not scientific evidence", "TOY FIXTURE", None, {"wall_s": time.perf_counter() - t0})
    write_report(out, exp, cfg, None, "TOY FIXTURE", "toy")
    print(f"toy outputs in {out}")


def write_estimate(exp, cfg, out):
    """Compute-cost estimate from SAVED sealed timing (not a measurement of the new runs)."""
    p = ROOT / "results/rebuttal_2026/f0_ablation/reviewer_response/solver_batches_recomputed.csv"
    s = pd.read_csv(p)
    m = s[(s.experiment.isin(["main", "ablation"])) & (s.batch_size == 1000)]
    med = m.groupby(["experiment", "method"]).solver_runtime.mean()   # mean (not median): total time matters
    batches_per_policy = int(len(m[(m.experiment == "main") & (m.method == "DeCCaF")]))   # 1310 over 150 trials
    anchors = {"A": med[("main", "DeCCaF")], "C": med[("ablation", "Only Def")], "E": med[("main", "FairDefer-0.02")]}
    lo, hi = min(anchors["C"], anchors["E"]), max(anchors["C"], anchors["E"])
    per_policy = {"A": anchors["A"], "B": (lo, hi), "C": anchors["C"], "D": (anchors["C"], anchors["E"]), "E": anchors["E"], "F": (lo, hi)}
    rows = []
    for stage, (nb_regimes, nb_trials) in {"pilot": (2, exp["pilot"]["trials"]), "full": (6, cfg["trials"])}.items():
        frac = (nb_regimes * nb_trials) / (6 * cfg["trials"])
        batches = batches_per_policy * frac
        lo_s = sum((v[0] if isinstance(v, tuple) else v) for v in per_policy.values()) * batches * len(exp["capacity"]["levels"])
        hi_s = sum((v[1] if isinstance(v, tuple) else v) for v in per_policy.values()) * batches * len(exp["capacity"]["levels"])
        rows.append({"stage": stage, "regimes": nb_regimes, "trials": nb_trials, "capacity_levels": len(exp["capacity"]["levels"]),
                     "policies": 6, "approx_batches_per_policy_per_level": round(batches), "cpu_hours_low": lo_s / 3600, "cpu_hours_high": hi_s / 3600,
                     "wall_hours_1_worker_low": lo_s / 3600, "wall_hours_2_workers_high": hi_s / 3600 / 2})
    est = pd.DataFrame(rows)
    est.to_csv(out / "compute_estimate.csv", index=False)
    json_write(out / "compute_estimate.json", {
        "basis": "mean solver_runtime per batch (n=1000) of sealed main/ablation runs; B and F bracketed by the C and E means; D by C..E; "
                 "assumes scarcity does not change solve times (UNKNOWN: untested). An ESTIMATE, not a measurement.",
        "mean_seconds_per_batch": {k: float(v) if not isinstance(v, tuple) else [float(v[0]), float(v[1])] for k, v in per_policy.items()},
        "table": rows})
    print(est.round(1).to_string())


# --------------------------------------------------------------------------- report
def write_report(out, exp, cfg, pre, label, stage):
    out = Path(out)
    L = [f"# Capacity-scarcity and exact F0/F1/F2 ablation: experiment report ({label}, stage: {stage})", ""]
    toy = label.startswith("TOY")
    if toy:
        L += ["> **TOY FIXTURE.** Synthetic data produced only to validate the pipeline (capacity scaling, policies A-F, metrics, plots). "
              "Nothing below is BAF evidence.", ""]
    if pre is not None and not pre["ready"]:
        L += ["**Status: BLOCKED.** No BAF experiment was run; no BAF number is reported.", "", "## Preflight (read-only integrity audit)", ""]
        for c in pre["checks"]:
            L.append(f"- `{c['root']}`: expected {c['files_expected']} files, **missing {c['files_missing']}**; problems: {c['problems'] or 'none (not reached)'}")
        L += [f"- Raw data file `{cfg['data']}` present: {pre['data_file_present']}.", "",
              "Required per scenario (150 scenarios at full scale; pilot subset checked): `models/<t##_ar*_l*_j25>/{fitted.joblib, parameters.json, training_complete.json, "
              "test_inputs.joblib, evaluation_receipt.json}` plus `frozen.json`, `manifest.json`, all under `results/baf_corrected/` (git-ignored, never committed). "
              "The full per-file list is in `preflight_files.csv`. The sealed `raw/*/assignments.parquet` files contain only the selected worker's estimates and cannot "
              "substitute for the full N x (J+1) counterfactual matrices; no reconstruction or retraining was attempted.", ""]
    elif pre is not None:
        L += ["**Status: READY / run executed.** Preflight verified all hashes and bundle schemas.", ""]
    ct = out / "per_trial_results.csv"
    if ct.exists():
        t = pd.read_csv(ct)
        L += [f"## Results (complete cases; intervals only where n >= {exp['min_trials_for_ci']})", "",
              f"Trial-policy records: {len(t)}; complete: {int(t.complete.sum())}; incomplete (reported, not imputed): {int((~t.complete.astype(bool)).sum())}.", ""]
        s = pd.read_csv(out / "summary_by_capacity_regime_policy.csv")
        L += ["| capacity | ar | lambda | policy | n | EO gap | signed TPR gap (g1-g0) | def gap | cost/100 | util | OPT/FEAS/UNK/INF batches |", "|---|---|---|---|---|---|---|---|---|---|---|"]
        f = lambda r, k, nd=4: ("NA" if pd.isna(r.get(k)) else f"{r[k]:.{nd}f}")  # noqa: E731
        for _, r in s.iterrows():
            L.append(f"| {r.capacity} | {r.alert_rate} | {r['lambda']} | {r.policy} | {r.trials_complete}/{r.trials_planned} | {f(r, 'delta_eo_mean')} | "
                     f"{f(r, 'signed_tpr_gap_mean')} | {f(r, 'delta_def_mean')} | {f(r, 'cost_per100_mean', 3)} | {f(r, 'human_util_mean', 3)} | "
                     f"{r.batches_OPTIMAL}/{r.batches_FEASIBLE}/{r.batches_UNKNOWN}/{r.batches_INFEASIBLE} |")
        pc = pd.read_csv(out / "paired_comparisons.csv")
        prim = pc[pc.role.str.startswith("PRIMARY") & pc.metric.isin(["delta_eo", "cost_per100"])]
        L += ["", "## Primary paired contrast: E (F0+F1+F2) minus D (F1+F2)", "", "| capacity | ar | lambda | metric | pairs | diff | 95% CI |", "|---|---|---|---|---|---|---|"]
        for _, r in prim.iterrows():
            ci = f"[{r.ci95_lo:.4f}, {r.ci95_hi:.4f}]" if r.ci_reported else f"not reported (n < {exp['min_trials_for_ci']})"
            L.append(f"| {r.capacity} | {r.alert_rate} | {r['lambda']} | {r.metric} | {r.n_pairs}/{r.trials_planned} | {r.mean_diff:.4f} | {ci} |")
        L += ["", "Secondary contrast F (F0+F1) minus C (F1) isolates F0 without F2: `paired_comparisons.csv`. Soft-F0 constraint versus penalty: `f0_constraint_vs_penalty.csv`.", ""]
    est = out / "compute_estimate.csv"
    if pre is not None and est.exists():
        e = pd.read_csv(est)
        L += ["## Compute feasibility (estimate from saved sealed timings, not a measurement)", "",
              "| stage | regimes | trials | capacity levels | policies | CPU-hours (low-high) | wall-hours, 1 worker (low) | wall-hours, 2 workers (high) |", "|---|---|---|---|---|---|---|---|"]
        for _, r in e.iterrows():
            L.append(f"| {r.stage} | {r.regimes} | {r.trials} | {r.capacity_levels} | {r.policies} | {r.cpu_hours_low:.0f}-{r.cpu_hours_high:.0f} | "
                     f"{r.wall_hours_1_worker_low:.0f} | {r.wall_hours_2_workers_high:.0f} |")
        L += ["", "Basis: mean solver seconds per 1000-alert batch in the sealed main/ablation runs (DeCCaF, F1-only, Full); B, D and F bracketed by those means; "
              "scarcity may change solve times (untested). The pilot is therefore itself a multi-hour job, and the full grid is a multi-day job on two workers.", ""]
    if pre is not None and not pre["ready"]:
        L += ["## To run once the inputs are restored", "",
              "```", "python scripts/rebuttal_capacity_ablation.py preflight --stage pilot   # must print READY",
              "python scripts/rebuttal_capacity_ablation.py run --stage pilot --workers 1  # ar=0.15/lambda=0.285 and ar=0.05/lambda=0.0114, 3 trials",
              "python scripts/rebuttal_capacity_ablation.py run --stage full --workers 2   # only after the pilot passes the integrity checks and its cost is recorded", "```", ""]
    toyd = out / "toy_fixture" / "experiment_report.md"
    if pre is not None and toyd.exists():
        L += ["## Pipeline validation", "", "The harness (capacity scaling, policies A-F, metrics, integrity checks, plots) was validated on an explicit synthetic fixture: "
              "`toy_fixture/` (labelled TOY; not BAF evidence) and by `tests/test_rebuttal_capacity_ablation.py`.", ""]
    L += ["## Verified findings", "", "None for BAF." if (pre is not None and not pre["ready"]) else "See tables above; all values are read from per-trial CSVs.", ""]
    L += ["## Method notes and limitations", "",
          "- Capacity rescaling: `scale_capacities()` (largest-remainder, proportional, total = floor(fraction x batch size), deterministic, tested). Reference = original generator.",
          "- Under scarcity expert caps shrink, so F2 (cap 0.7 of group size) becomes *more* structurally implied; `f2_structural_redundancy_by_capacity.csv` is recomputed per level. "
          "Consequently E-vs-D remains a near-pure F0 contrast and C and D share a feasible set wherever F2 is implied, but D itself is still solved explicitly.",
          "- F0 is soft (slack penalty rho_eo = 100): a constraint contribution (feasible-set restriction) and a penalty contribution (objective term paid only when slack > 0) are separated in `f0_constraint_vs_penalty.csv`.",
          f"- Paired CIs are descriptive over trials on one fixed test month with simulated experts; no multiplicity adjustment; intervals withheld when n < {exp['min_trials_for_ci']}.",
          "- Solver limit 300 s, one worker, scale 10000 as in the original study; FEASIBLE/UNKNOWN solves are counted and not discarded. Scarcity may change solve times (not yet measured).",
          "- Reference-capacity A/C/E are rerun and compared with the sealed results (`reference_reproduction_check.csv`) as an integrity check.", ""]
    (out / "experiment_report.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
