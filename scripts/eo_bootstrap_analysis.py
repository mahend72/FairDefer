"""NEW rebuttal analysis: can finite positive counts explain weak expected-vs-realised EO association?

Reads saved sealed assignments only (read-only). Never routes, trains, or solves CP-SAT.
Assignments are fixed; labels/decisions are resampled from the saved surrogate.
Outputs go to results/rebuttal_2026/eo_bootstrap/ (separate from all sealed evidence).

    python scripts/eo_bootstrap_analysis.py --reps 100 --workers 2 --out <dir>
"""
import argparse
import hashlib
import json
import multiprocessing as mp
import platform
import sys
import zlib
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
from eo_bootstrap_core import (MODES, MODE_ID, binomial_se, corr_reference, eligible_groups,  # noqa: E402
                               gaps_from_counts, heterogeneous_se, observed_corr, percentile_p,
                               simulate_counts)
from fairdefer.metrics import confidence_interval  # noqa: E402

BASE_SEED = 20261122
DELTA, MIN_MASS = 1.0, 5.0     # frozen definitions (checked against manifest config at run time)
KEYS = ["experiment", "alert_rate", "lambda", "grouping", "capacity_regime", "batch_size", "experts", "method"]
STRATUM = ["alert_rate", "lambda", "method"]
REGIME = ["alert_rate", "lambda"]
FOCUS = ["DeCCaF", "FairDefer-0.02", "FairDefer-0.05"]
DEFAULT_OUT = Path("results/rebuttal_2026/eo_bootstrap")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def gap(v):
    v = np.asarray(v, float)
    return float(np.ptp(v)) if len(v) >= 2 and np.isfinite(v).all() else float("nan")


# --------------------------------------------------------------------------- per scenario
def process_scenario(task):
    root, rel, reps, base_seed = task
    root, folder = Path(root), Path(root) / rel
    trial = pd.read_csv(folder / "trial.csv").iloc[0]
    name = str(trial["scenario"])
    ident = {k: trial[k] for k in KEYS + ["trial", "seed", "scenario"]}
    lam = float(trial["lambda"])
    df = pd.read_parquet(folder / "assignments.parquet")
    a_hash = sha(folder / "assignments.parquet")
    caps = {int(r["batch"]): r["capacities"] for r in json.loads((folder / "solver.json").read_text())}
    alpha = trial["alpha_consult"]
    counts, batches, boots, f2 = [], [], {m: [] for m in MODES}, []
    for batch, f in df.groupby("batch", sort=True):
        f = f.reset_index(drop=True)
        p, fn, grp = f.p_hat.to_numpy(float), f.estimated_fn.to_numpy(float), f.group.to_numpy()
        y, dec = f.label_eval.to_numpy(), f.decision.to_numpy()
        ids, mass, elig = eligible_groups(p, grp, MIN_MASS)
        rows, tprs_real, tprs_exp = [], [], []
        for g, m_g, e_g in zip(ids, mass, elig):
            mk = grp == g
            pos = mk & (y == 1)
            exp_tpr = float((p[mk] * (1 - fn[mk])).sum() / max(m_g, DELTA))
            real_tpr = float(dec[pos].mean()) if pos.any() else np.nan
            rows.append({**ident, "batch": int(batch), "group": int(g), "n_alerted": int(mk.sum()),
                         "positive_n": int(pos.sum()), "expected_positive_mass": float(m_g),
                         "expected_tpr": exp_tpr, "realised_tpr": real_tpr, "eligible": bool(e_g),
                         "se_binomial_plugin": float(binomial_se(real_tpr, pos.sum())) if pos.any() else np.nan,
                         "se_heterogeneous_given_labels": heterogeneous_se(fn[pos]) if pos.any() else np.nan,
                         "se_binomial_expected": float(binomial_se(exp_tpr, m_g)) if m_g > 0 else np.nan})
            if e_g:
                tprs_real.append(real_tpr)
                tprs_exp.append(exp_tpr)
        n_el = int(elig.sum())
        reason = "included"
        if n_el < 2:
            reason = "fewer than two expected-mass-eligible groups"
        elif any(r["positive_n"] == 0 for r, e in zip(rows, elig) if e):
            reason = "an eligible group has no realised positives"
        included = reason == "included"
        exp_eo, real_eo = gap(tprs_exp), gap(tprs_real)
        signed_obs = tprs_real[0] - tprs_real[1] if n_el == 2 else np.nan
        signed_exp = tprs_exp[0] - tprs_exp[1] if n_el == 2 else np.nan
        # batch-level binomial-SE of the gap (independent groups), plug-in and heterogeneous
        el_rows = [r for r in rows if r["eligible"]]
        se_gap = {k: float(np.sqrt(sum(r[k] ** 2 for r in el_rows))) if n_el >= 2 else np.nan
                  for k in ("se_binomial_plugin", "se_heterogeneous_given_labels", "se_binomial_expected")}
        for r in rows:
            r.update(batch_expected_eo=exp_eo, batch_realised_eo=real_eo, batch_included=included,
                     batch_gap_se_binomial_plugin=se_gap["se_binomial_plugin"],
                     batch_gap_se_heterogeneous=se_gap["se_heterogeneous_given_labels"],
                     batch_gap_se_binomial_expected=se_gap["se_binomial_expected"])
        counts.extend(rows)
        batches.append({**ident, "batch": int(batch), "n": len(f), "expected_eo": exp_eo,
                        "realised_eo": real_eo, "included": included, "reason": reason,
                        "signed_obs": signed_obs, "signed_exp": signed_exp})
        if n_el >= 2:
            for mode in MODES:
                rng = np.random.default_rng(np.random.SeedSequence(
                    [base_seed, zlib.crc32(name.encode()), int(batch), MODE_ID[mode]]))
                _, P, TP = simulate_counts(p, fn, grp, y, rng, reps, mode)
                A, S, U = gaps_from_counts(P, TP, elig)
                boots[mode].append((int(batch), A.astype(np.float32), S.astype(np.float32), int(U.sum())))
        if np.isfinite(alpha):
            cap_list = np.asarray(caps[int(batch)])
            for g in ids:
                mk = grp == g
                n_g = int(mk.sum())
                bound = int(np.floor(alpha * n_g + 1e-9))
                per_expert = np.bincount(f.worker[mk], minlength=len(cap_list) + 1)[1:]
                f2.append({**ident, "batch": int(batch), "group": int(g), "n_group": n_g,
                           "alpha_consult": float(alpha), "f2_cap_per_expert": bound,
                           "max_expert_capacity": int(cap_list.max()),
                           "capacity_below_cap_for_all_experts": bool(cap_list.max() <= bound),
                           "observed_max_expert_count": int(per_expert.max()),
                           "observed_at_cap": bool(per_expert.max() >= bound)})
    # stream-level absolute metrics (same definitions as fairdefer.metrics.evaluate)
    y, dec, grp, w = (df[c].to_numpy() for c in ("label_eval", "decision", "group", "worker"))
    cost = lam * ((y == 0) & (dec == 1)) + ((y == 1) & (dec == 0))
    gs = np.unique(grp)
    tpr = [float(dec[(grp == g) & (y == 1)].mean()) if ((grp == g) & (y == 1)).any() else np.nan for g in gs]
    dr = [float((w[grp == g] > 0).mean()) for g in gs]
    cr = [float(cost[grp == g].mean()) for g in gs]
    _, mass_s, el_s = eligible_groups(df.p_hat.to_numpy(float), grp, MIN_MASS)
    absolute = {**ident, "n": len(df), "stream_delta_eo": gap(tpr), "stream_realised_eo_eligible": gap(np.array(tpr)[el_s]),
                "deferral_rate": float((w > 0).mean()), "delta_def": gap(dr), "cost_per100": float(100 * cost.mean()),
                "delta_cost": gap(cr), **{f"deferral_rate_g{int(g)}": v for g, v in zip(gs, dr)},
                **{f"cost_g{int(g)}": v for g, v in zip(gs, cr)},
                "saved_delta_eo": float(trial["delta_eo"]), "saved_delta_def": float(trial["delta_def"]),
                "saved_delta_cost": float(trial["delta_cost"]), "saved_deferral_rate": float(trial["deferral_rate"]),
                "saved_cost_per100": float(trial["cost_per100"]), "saved_realised_eo": float(trial["realised_eo"])}
    return {"name": name, "ident": ident, "counts": counts, "batches": batches, "boots": boots, "f2": f2,
            "absolute": absolute, "assign_sha": a_hash}


# --------------------------------------------------------------------------- statistics
def qs(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if not len(x):
        return [np.nan] * 5
    return [float(x.mean()), float(x.std(ddof=1)) if len(x) > 1 else np.nan,
            *[float(v) for v in np.quantile(x, [.025, .5, .975])]]


def compare(rows, base, level, mode, metric, obs, ref, n_units, extra=None):
    ref = np.asarray(ref, float)
    m, s, lo, med, hi = qs(ref)
    f, pv = percentile_p(obs, ref)
    rows.append({**base, "level": level, "variant": mode, "metric": metric, "n_units": n_units,
                 "observed": obs, "boot_mean": m, "boot_sd": s, "boot_q025": lo, "boot_median": med,
                 "boot_q975": hi, "obs_percentile": f, "p_two_sided_conditional": pv,
                 "n_valid_reps": int(np.isfinite(ref).sum()), "n_reps": len(ref),
                 "outside_95_band": bool(np.isfinite(obs) and np.isfinite(lo) and (obs < lo or obs > hi)),
                 **(extra or {})})


def sd1(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(x.std(ddof=1)) if len(x) > 1 else float("nan")


def analyse(batches, boots):
    """batches: DataFrame of included batches (one row per boot array); boots: mode->dict(scenario,batch)->(A,S,U)."""
    out = []
    point = {}   # (mode, regime, method) -> (e_t, o_t, Bt) trial-level units for regime aggregation
    for mode in MODES:
        for key, g in batches.groupby(STRATUM, sort=True):
            base = dict(zip(STRATUM, key))
            g = g.sort_values(["trial", "batch"])
            arrs = [boots[mode][(r.scenario, r.batch)] for r in g.itertuples()]
            A = np.stack([a[0] for a in arrs]).astype(float)
            S = np.stack([a[1] for a in arrs]).astype(float)
            und = sum(a[2] for a in arrs)
            e, o, so, se_ = g.expected_eo.to_numpy(), g.realised_eo.to_numpy(), g.signed_obs.to_numpy(), g.signed_exp.to_numpy()
            nb, R = A.shape
            ex = {"n_batch_reps_undefined": und, "undefined_fraction": und / (nb * R)}
            pr, sr = corr_reference(e, A)
            op, os_ = observed_corr(e, o)
            compare(out, base, "batch", mode, "pearson_expected_vs_realised", op, pr, nb, ex)
            compare(out, base, "batch", mode, "spearman_expected_vs_realised", os_, sr, nb, ex)
            compare(out, base, "batch", mode, "sd_realised_eo", sd1(o), np.nanstd(A, axis=0, ddof=1), nb, ex)
            compare(out, base, "batch", mode, "mean_realised_eo", float(o.mean()), np.nanmean(A, axis=0), nb, ex)
            compare(out, base, "batch", mode, "mean_abs_disagreement", float(np.abs(o - e).mean()),
                    np.nanmean(np.abs(A - e[:, None]), axis=0), nb, ex)
            compare(out, base, "batch", mode, "rmse_disagreement", float(np.sqrt(((o - e) ** 2).mean())),
                    np.sqrt(np.nanmean((A - e[:, None]) ** 2, axis=0)), nb, ex)
            compare(out, base, "batch", mode, "mean_signed_tpr_diff", float(np.nanmean(so)), np.nanmean(S, axis=0), nb, ex)
            compare(out, base, "batch", mode, "sd_signed_tpr_diff", sd1(so), np.nanstd(S, axis=0, ddof=1), nb, ex)
            out.append({**base, "level": "batch", "variant": mode, "metric": "expected_eo_structure", "n_units": nb,
                        "observed": float(e.mean()), "boot_mean": np.nan, "boot_sd": float(e.std(ddof=1)),
                        "boot_q025": float(e.min()), "boot_median": float(np.median(e)), "boot_q975": float(e.max()),
                        "note": "fixed (not resampled): mean / sd / min / median / max of expected EO"})
            out.append({**base, "level": "batch", "variant": mode, "metric": "mean_batchwise_boot_sd_of_realised_eo",
                        "n_units": nb, "observed": np.nan, "boot_mean": float(np.nanmean(np.nanstd(A, axis=1, ddof=1))),
                        "note": "mean over batches of the within-batch bootstrap SD"})
            # trial-level aggregation: mean over each trial's batches (cases are reused across trials)
            trials = g.trial.to_numpy()
            ut = np.unique(trials)
            et = np.array([e[trials == t].mean() for t in ut])
            ot = np.array([o[trials == t].mean() for t in ut])
            Bt = np.stack([np.nanmean(A[trials == t], axis=0) for t in ut])
            pr, sr = corr_reference(et, Bt)
            op, os_ = observed_corr(et, ot)
            compare(out, base, "trial_mean", mode, "pearson_expected_vs_realised", op, pr, len(ut))
            compare(out, base, "trial_mean", mode, "spearman_expected_vs_realised", os_, sr, len(ut))
            compare(out, base, "trial_mean", mode, "sd_realised_eo", sd1(ot), np.nanstd(Bt, axis=0, ddof=1), len(ut))
            point[(mode, key[0], key[1], key[2])] = (et, ot, Bt)
        # regime-level (across methods): NEW pooled aggregation, descriptive only
        for (ar, lam), _ in batches.groupby(REGIME, sort=True):
            for label, methods in (("regime_all_methods_trial_mean", None), ("regime_fairdefer_trial_mean", ["FairDefer-0.02", "FairDefer-0.05"])):
                ks = [k for k in point if k[0] == mode and k[1] == ar and k[2] == lam and (methods is None or k[3] in methods)]
                if len(ks) < 2:
                    continue
                et = np.concatenate([point[k][0] for k in ks])
                ot = np.concatenate([point[k][1] for k in ks])
                Bt = np.concatenate([point[k][2] for k in ks])
                base = {"alert_rate": ar, "lambda": lam, "method": "ALL" if methods is None else "FairDefer-0.02+0.05"}
                pr, sr = corr_reference(et, Bt)
                op, os_ = observed_corr(et, ot)
                compare(out, base, label, mode, "pearson_expected_vs_realised", op, pr, len(et))
                compare(out, base, label, mode, "spearman_expected_vs_realised", os_, sr, len(et))
    return pd.DataFrame(out)


def count_distribution(counts):
    c = counts[counts.eligible & counts.batch_included]
    rows = []
    for (ar, lam, grp), f in c.groupby(["alert_rate", "lambda", "group"]):
        rows.append({"alert_rate": ar, "lambda": lam, "group": grp, "eligible_group_batches": len(f),
                     **{f"positive_n_{k}": float(v) for k, v in zip(["min", "q05", "q25", "median", "q75", "q95", "max"],
                        np.quantile(f.positive_n, [0, .05, .25, .5, .75, .95, 1]))},
                     "positive_n_mean": float(f.positive_n.mean()),
                     "share_lt_30": float((f.positive_n < 30).mean()), "share_lt_50": float((f.positive_n < 50).mean()),
                     "median_n_alerted": float(f.n_alerted.median()),
                     "median_expected_mass": float(f.expected_positive_mass.median())})
    return pd.DataFrame(rows)


def absolute_tables(absolute, bt, paired):
    keep = absolute[absolute.method.isin(FOCUS)].copy()
    ba = bt[bt.included].groupby(["scenario"]).realised_eo.mean().rename("batch_mean_abs_realised_eo")
    keep = keep.merge(ba, left_on="scenario", right_index=True, how="left")
    metrics = ["stream_delta_eo", "batch_mean_abs_realised_eo", "deferral_rate", "deferral_rate_g0", "deferral_rate_g1",
               "delta_def", "cost_g0", "cost_g1", "delta_cost", "cost_per100"]
    rows = []
    for key, g in keep.groupby(["alert_rate", "lambda", "method"], sort=True):
        r = dict(zip(["alert_rate", "lambda", "method"], key), trials=len(g))
        for m in metrics:
            ci = confidence_interval(g[m])
            r[m + "_mean"], r[m + "_ci95_half"], r[m + "_missing_n"] = ci["mean"], ci["ci95_half"], ci["missing_n"]
        rows.append(r)
    table = pd.DataFrame(rows)
    checks = []
    for m, s in (("stream_delta_eo", "saved_delta_eo"), ("delta_def", "saved_delta_def"), ("delta_cost", "saved_delta_cost"),
                 ("deferral_rate", "saved_deferral_rate"), ("cost_per100", "saved_cost_per100"),
                 ("stream_realised_eo_eligible", "saved_realised_eo")):
        d = (absolute[m] - absolute[s]).abs()
        both_nan = absolute[m].isna() & absolute[s].isna()
        checks.append({"check": f"recomputed {m} vs trial.csv {s} (all 1200 scenarios)",
                       "max_abs_diff": float(d[~both_nan].max()), "n": int(len(d)), "passed": bool(d[~both_nan].max() < 1e-9)})
    # FairDefer - DeCCaF mean differences vs published paired contrasts
    pt = paired[paired.baseline == "DeCCaF"]
    for mname, col in (("stream_delta_eo", "delta_eo"), ("delta_def", "delta_def"), ("delta_cost", "delta_cost")):
        worst = 0.0
        for (ar, lam, method), g in keep.groupby(["alert_rate", "lambda", "method"]):
            if method == "DeCCaF":
                continue
            base = keep[(keep.alert_rate == ar) & (keep["lambda"] == lam) & (keep.method == "DeCCaF")].set_index("trial")[mname]
            diff = (g.set_index("trial")[mname] - base).mean()
            pub = pt[(pt.alert_rate == ar) & (pt["lambda"] == lam) & (pt.method == method)][f"{col}_difference_mean"].iloc[0]
            worst = max(worst, abs(diff - pub))
        checks.append({"check": f"mean paired (method - DeCCaF) {mname} vs paired_tradeoffs.csv {col}_difference_mean",
                       "max_abs_diff": worst, "n": int(len(pt[pt.method != 'DeCCaF'])), "passed": bool(worst < 1e-9)})
    return table, keep, pd.DataFrame(checks)


# --------------------------------------------------------------------------- plot
def figure(obs, path):
    d = obs[(obs.level == "batch") & (obs.variant == "full")]
    regimes = sorted(d[REGIME].drop_duplicates().itertuples(index=False))
    methods = sorted(d.method.unique())
    fig, axes = plt.subplots(2, len(regimes), figsize=(3.3 * len(regimes), 7.2), layout="constrained")
    for j, (ar, lam) in enumerate(regimes):
        for i, (metric, title) in enumerate((("sd_realised_eo", "SD of realised batch EO"),
                                              ("pearson_expected_vs_realised", "Pearson(expected EO, realised EO)"))):
            ax = axes[i, j]
            f = d[(d.alert_rate == ar) & (d["lambda"] == lam) & (d.metric == metric)].set_index("method").reindex(methods)
            y = np.arange(len(methods))
            ax.hlines(y, f.boot_q025, f.boot_q975, color="#9aa7b4", lw=6, label="bootstrap 95% band (surrogate correct)")
            ax.plot(f.boot_mean, y, "|", color="#33414e", ms=10)
            ax.plot(f.observed, y, "o", color="#d1495b", label="observed")
            ax.set_yticks(y)
            ax.set_yticklabels(methods if j == 0 else [], fontsize=8)
            ax.set_ylim(len(methods) - .5, -.5)
            ax.set_title(f"alert {ar:g}, λ={lam:g}" if i == 0 else "", fontsize=9)
            ax.set_xlabel(title, fontsize=8)
            if metric.startswith("pearson"):
                ax.axvline(0, color="k", lw=.5, ls=":")
    axes[0, 0].legend(fontsize=6, loc="lower right")
    fig.suptitle("Observed EO dispersion / EO association vs parametric-bootstrap reference (full model; fixed assignments)", fontsize=10)
    fig.savefig(path, dpi=160)
    plt.close(fig)


# --------------------------------------------------------------------------- main
def run(results, out, reps, workers, limit=None):
    results, out = Path(results), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    pv = results / "audit/prediction_validation"
    manifest = json.loads((results / "manifest.json").read_text())["config"]["fairness"]
    if manifest["delta"] != DELTA or manifest["min_mass"] != MIN_MASS:
        raise ValueError("Frozen EO definitions differ from this script's constants")
    frozen = json.loads((results / "audit/main_results_manifest.json").read_text())
    integrity = {}
    try:   # read-only reuse of the repository's own seal verification
        from eo_reconciliation import accepted_evidence
        accepted_evidence(results)
        integrity["accepted_evidence_seal"] = "verified"
    except Exception as exc:   # record, do not hide
        integrity["accepted_evidence_seal"] = f"NOT VERIFIED: {type(exc).__name__}: {exc}"
    scenarios = sorted(frozen["scenarios"], key=lambda s: s["raw_result_artifact"])
    if limit:
        scenarios = scenarios[:limit]
    tasks = [(str(results), str(Path(s["raw_result_artifact"]).parent), reps, BASE_SEED) for s in scenarios]
    counts, batches, absolute, f2, hashes = [], [], [], [], {}
    boots = {m: {} for m in MODES}
    with mp.get_context("fork").Pool(workers) as pool:
        for k, r in enumerate(pool.imap(process_scenario, tasks, chunksize=1), 1):
            counts.extend(r["counts"]); batches.extend(r["batches"]); absolute.append(r["absolute"])
            f2.extend(r["f2"]); hashes[r["name"]] = r["assign_sha"]
            for m in MODES:
                for b, A, S, U in r["boots"][m]:
                    boots[m][(r["name"], b)] = (A, S, U)
            if k % 50 == 0 or k == len(tasks):
                print(f"[{k}/{len(tasks)}] scenarios done", flush=True)
    counts, bt, absolute = pd.DataFrame(counts), pd.DataFrame(batches), pd.DataFrame(absolute)
    # ---- numerical checks against the published batch audit
    checks = []
    old = pd.read_csv(pv / "eo_batches.csv")
    idk = KEYS + ["trial", "batch"]
    if limit:
        old = old[old.scenario.isin(bt.scenario.unique())]
    mg = old.merge(bt, on=idk, suffixes=("_pub", "_new"), validate="1:1")
    checks.append({"check": "batch population identical to eo_batches.csv", "passed": bool(len(mg) == len(old) == len(bt)), "n": len(bt)})
    for c in ("expected_eo", "realised_eo"):
        d = float(np.nanmax(np.abs(mg[c + "_pub"] - mg[c + "_new"])))
        checks.append({"check": f"{c} equals published eo_batches.csv", "max_abs_diff": d, "passed": d < 1e-12, "n": len(mg)})
    checks.append({"check": "inclusion flags/reasons equal published",
                   "passed": bool((mg.included_pub == mg.included_new).all() and (mg.reason_pub == mg.reason_new).all()), "n": len(mg)})
    oldg = pd.read_csv(pv / "eo_group_counts_mass.csv")
    if limit:
        oldg = oldg[oldg.scenario.isin(counts.scenario.unique())]
    mg2 = oldg.merge(counts, on=idk + ["group"], suffixes=("_pub", "_new"), validate="1:1")
    checks.append({"check": "group n equals published eo_group_counts_mass.csv", "passed": bool((mg2["n"] == mg2["n_alerted"]).all()), "n": len(mg2)})
    checks.append({"check": "group positive_n equals published", "passed": bool((mg2["positive_n_pub"] == mg2["positive_n_new"]).all()), "n": len(mg2)})
    for c in ("expected_positive_mass", "expected_tpr"):
        d = float(np.abs(mg2[c + "_pub"] - mg2[c + "_new"]).max())
        checks.append({"check": f"group {c} equals published", "max_abs_diff": d, "passed": d < 1e-9, "n": len(mg2)})
    d = float(np.nanmax(np.abs(mg2.realised_tpr_pub - mg2.realised_tpr_new)))
    checks.append({"check": "group realised_tpr equals published", "max_abs_diff": d, "passed": d < 1e-12, "n": len(mg2)})
    # ---- statistics
    inc = bt[bt.included]
    obs = analyse(inc, boots)
    paired = pd.read_csv(results / "audit/main_stage/paired_tradeoffs.csv")
    atable, adetail, achecks = absolute_tables(absolute, bt, paired) if not limit else (pd.DataFrame(), absolute, pd.DataFrame())
    checks_df = pd.concat([pd.DataFrame(checks), achecks], ignore_index=True)
    # replicate-0 sanity: bootstrap mean signed/abs gaps finite
    dist = count_distribution(counts)
    cols_boot = ["alert_rate", "lambda", "method", "level", "variant", "metric", "n_units", "boot_mean", "boot_sd",
                 "boot_q025", "boot_median", "boot_q975", "n_valid_reps", "n_reps", "n_batch_reps_undefined", "undefined_fraction", "note"]
    summary = obs[[c for c in cols_boot if c in obs]]
    comp = obs[obs.metric != "expected_eo_structure"].drop(columns=["note", "n_batch_reps_undefined"], errors="ignore")
    comp = comp[comp.observed.notna()]
    out_files = {"eo_positive_counts.csv": counts, "eo_positive_count_distribution.csv": dist,
                 "eo_bootstrap_summary.csv": summary, "eo_observed_vs_bootstrap.csv": comp,
                 "absolute_fairness_metrics.csv": atable, "absolute_fairness_trials.csv": adetail,
                 "numerical_checks.csv": checks_df, "f2_redundancy_groups.csv": pd.DataFrame(f2)}
    for name, frame in out_files.items():
        frame.to_csv(out / name, index=False)
    figure(obs, out / "eo_observed_vs_bootstrap.png")
    agg = hashlib.sha256("".join(f"{k}:{v}\n" for k, v in sorted(hashes.items())).encode()).hexdigest()
    prov = {"created_utc": datetime.now(timezone.utc).isoformat(), "analysis_status": "NEW analysis (not a published/sealed result)",
            "reps": reps, "workers": workers, "base_seed": BASE_SEED,
            "seed_rule": "SeedSequence([base_seed, crc32(scenario_name), batch, mode_id]); mode_id full=0, decision_only=1",
            "scenarios": len(tasks), "limit": limit, "eligible_batches": int(len(inc)), "total_batches": int(len(bt)),
            "delta": DELTA, "min_mass": MIN_MASS, "undefined_realised_eo": {m: int(sum(v[2] for v in boots[m].values())) for m in MODES},
            "bootstrapped_batch_total": {m: len(boots[m]) for m in MODES},
            "integrity": integrity, "all_numerical_checks_passed": bool(checks_df.passed.all()),
            "source_sha256": {n: sha(HERE / n) for n in ("eo_bootstrap_analysis.py", "eo_bootstrap_core.py")},
            "input_sha256": {p: sha(results / p) for p in ["manifest.json", "audit/main_results_manifest.json",
                             "audit/prediction_validation/manifest.json", "audit/prediction_validation/eo_batches.csv",
                             "audit/prediction_validation/eo_group_counts_mass.csv", "audit/main_stage/paired_tradeoffs.csv"]},
            "assignments_parquet_aggregate_sha256": agg, "assignments_parquet_sha256": hashes,
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__},
            "missing_inputs": []}
    (out / "eo_bootstrap_provenance.json").write_text(json.dumps(prov, indent=2, sort_keys=True, default=str) + "\n")
    print(json.dumps({k: prov[k] for k in ("reps", "scenarios", "eligible_batches", "undefined_realised_eo", "all_numerical_checks_passed")}))
    return obs


def figure_only(out):
    """Redraw the figure from the saved CSV and refresh the provenance source hash (no recomputation)."""
    out = Path(out)
    figure(pd.read_csv(out / "eo_observed_vs_bootstrap.csv"), out / "eo_observed_vs_bootstrap.png")
    pp = out / "eo_bootstrap_provenance.json"
    prov = json.loads(pp.read_text())
    prov["source_sha256"] = {n: sha(HERE / n) for n in ("eo_bootstrap_analysis.py", "eo_bootstrap_core.py")}
    prov["figure_redrawn_from_csv_utc"] = datetime.now(timezone.utc).isoformat()
    pp.write_text(json.dumps(prov, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--reps", type=int, default=100)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--figure-only", action="store_true")
    ap.add_argument("--limit", type=int, default=None, help="debug: first N scenarios only")
    a = ap.parse_args()
    if a.figure_only:
        figure_only(a.out)
        raise SystemExit(0)
    if a.workers > 2:
        raise SystemExit("workers capped at 2")
    run(a.results, a.out, a.reps, a.workers, a.limit)
