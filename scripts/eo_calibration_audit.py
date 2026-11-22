"""NEW rebuttal analysis: calibration audit of the frozen risk scores within the alerted population.

Reads saved sealed assignments only (frozen p_hat, estimated_fn, month-7 labels). No retraining, recalibration of the
model, routing or CP-SAT. Writes only to results/rebuttal_2026/eo_bootstrap/calibration_audit/.

Unit of analysis. A "regime" is (alert_rate, lambda) (grouping=age, balanced capacity, 25 trials). Within a trial and
regime the alerted case set is identical for all 8 methods (verified), so case-level calibration uses one copy.
Trials reuse most test cases (~90% overlap), so every uncertainty statement is made at the CASE level:
  * cluster (case) bootstrap, and
  * a reference simulation in which each unique case has ONE Bernoulli label shared by all trials that alert it.
Per-trial statistics are reported descriptively and never combined as if independent.
"""
import argparse
import hashlib
import json
import platform
import sys
import zlib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
from eo_conditional_core import uniform  # noqa: E402

BASE_SEED = 20261122
OUT = Path("results/rebuttal_2026/eo_bootstrap/calibration_audit")
ORIG = Path("results/rebuttal_2026/eo_bootstrap")
MIN_MASS, DELTA = 5.0, 1.0
FOCUS = ("FairDefer-0.02", "FairDefer-0.05", "DeCCaF")
REG = ["alert_rate", "lambda"]


def saved_calibration(y, p, bins=10):
    """Verbatim copy of fairdefer.metrics.calibration (importing fairdefer.metrics would pull in ortools/CP-SAT).
    Equality with the saved alerted ECE/Brier is asserted in numerical_checks.csv."""
    y, p = np.asarray(y), np.asarray(p)
    idx = np.minimum((p * bins).astype(int), bins - 1)
    ece = sum(np.mean(idx == b) * abs(p[idx == b].mean() - y[idx == b].mean()) for b in range(bins) if np.any(idx == b))
    return {"n": len(y), "ece": float(ece), "brier": float(np.mean((p - y) ** 2))}


def confidence_interval(x):
    """Copy of fairdefer.metrics.confidence_interval (Student-t, finite values)."""
    x = np.asarray(x, float)
    finite = x[np.isfinite(x)]
    n = len(finite)
    half = float(stats.t.ppf(0.975, n - 1) * stats.sem(finite)) if n > 1 else float("nan")
    return {"mean": float(finite.mean()) if n else float("nan"), "ci95_half": half, "n": n}


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------- statistical helpers
def poisson_binomial_pmf(p):
    """Exact pmf of a sum of independent Bernoulli(p_i) by dynamic programming."""
    p = np.asarray(p, float)
    pmf = np.zeros(len(p) + 1)
    pmf[0] = 1.0
    for k, pi in enumerate(p):
        new = pmf[: k + 2] * (1 - pi)
        new[1:] += pmf[: k + 1] * pi
        pmf[: k + 2] = new
    return pmf


def pb_midp(obs, p):
    """Two-sided mid-p value of an observed count under Poisson-binomial(p)."""
    pmf = poisson_binomial_pmf(p)
    o = int(obs)
    lo, hi, pt = pmf[: o + 1].sum(), pmf[o:].sum(), pmf[o]
    return float(min(1.0, 2 * min(lo - 0.5 * pt, hi - 0.5 * pt)))


def logit(p):
    p = np.clip(p, 1e-8, 1 - 1e-8)
    return np.log(p / (1 - p))


def citl_and_slope(y, p):
    """Diagnostics only (nothing is fitted back to the model): calibration-in-the-large intercept with slope fixed at 1,
    and the logistic recalibration slope/intercept of y on logit(p)."""
    z, y = logit(p), np.asarray(y, float)
    a = 0.0
    for _ in range(50):                       # offset-only Newton
        mu = 1 / (1 + np.exp(-(z + a)))
        step = (y - mu).sum() / max((mu * (1 - mu)).sum(), 1e-12)
        a += step
        if abs(step) < 1e-10:
            break
    beta = np.array([0.0, 1.0])
    X = np.column_stack([np.ones_like(z), z])
    try:
        for _ in range(50):
            mu = 1 / (1 + np.exp(-(X @ beta)))
            W = mu * (1 - mu)
            step = np.linalg.solve(X.T @ (X * W[:, None]) + 1e-10 * np.eye(2), X.T @ (y - mu))
            beta = beta + step
            if np.abs(step).max() < 1e-10:
                break
    except np.linalg.LinAlgError:
        beta = np.array([np.nan, np.nan])
    return float(a), float(beta[0]), float(beta[1])


def cal_stats(y, p):
    y, p = np.asarray(y, float), np.asarray(p, float)
    n, O, E, V = len(y), y.sum(), p.sum(), (p * (1 - p)).sum()
    sc = saved_calibration(y, p)
    idx = np.minimum((p * 10).astype(int), 9)
    rel = sum(np.mean(idx == b) * (p[idx == b].mean() - y[idx == b].mean()) ** 2 for b in range(10) if (idx == b).any())
    prev = y.mean()
    citl, ic, slope = citl_and_slope(y, p)
    return {"n": n, "obs_pos": O, "exp_pos": E, "ratio_obs_over_exp": O / E, "diff_obs_minus_exp": O - E,
            "prevalence": prev, "mean_pred": p.mean(), "abs_error_pp": 100 * (prev - p.mean()),
            "var_ref": V, "z_ref": (O - E) / np.sqrt(V), "p_exact_midp": pb_midp(O, p),
            "brier": sc["brier"], "brier_const_prev": prev * (1 - prev),
            "brier_skill_vs_const_prev": 1 - sc["brier"] / (prev * (1 - prev)), "brier_reliability_10bin": float(rel),
            "ece10": sc["ece"], "citl_intercept": citl, "recal_intercept": ic, "recal_slope": slope}


def cluster_boot_ratio(case_idx, num, den, strata, nstrata, ncases, B, rng, chunk=250):
    """Case-cluster bootstrap of sum(num)/sum(den) within strata (instances pooled over trials).
    Each unique case gets one multinomial weight shared by every instance of that case."""
    A = sp.csr_matrix((num, (strata, case_idx)), shape=(nstrata, ncases))
    Bm = sp.csr_matrix((den, (strata, case_idx)), shape=(nstrata, ncases))
    out = []
    for s in range(0, B, chunk):
        m = rng.multinomial(ncases, np.full(ncases, 1.0 / ncases), size=min(chunk, B - s)).T.astype(float)
        out.append((A @ m) / (Bm @ m))
    return np.concatenate(out, axis=1)   # (nstrata, B)


# ----------------------------------------------------------------------------- data loading
def load_assignments(results, manifest):
    frames, verified = [], 0
    for s in manifest["scenarios"]:
        rel = str(Path(s["raw_result_artifact"]).parent / "assignments.parquet")
        path = results / rel
        digest = s["artifact_sha256"][rel]
        if sha(path) != digest:
            raise ValueError(f"hash mismatch {rel}")
        verified += 1
        d = pd.read_parquet(path, columns=["case_id", "batch", "group", "worker", "decision", "label_eval", "p_hat",
                                           "estimated_fn"])
        d["alert_rate"], d["lambda"], d["trial"], d["method"] = s["alert_rate"], s["lambda"], s["trial_id"], s["method"]
        frames.append(d)
    D = pd.concat(frames, ignore_index=True).rename(columns={"label_eval": "y", "p_hat": "p", "estimated_fn": "fn"})
    return D, verified


def build_cases(D):
    """One copy of the alerted case table per (regime, trial); verifies it is identical across methods."""
    keys = REG + ["trial"]
    ref = D[D.method == "OC"].sort_values(keys + ["case_id"]).reset_index(drop=True)
    cols = ["case_id", "batch", "group", "y", "p"]
    mism = 0
    for m, f in D[D.method != "OC"].groupby("method"):
        f = f.sort_values(keys + ["case_id"]).reset_index(drop=True)
        same = len(f) == len(ref) and all(np.array_equal(f[c].to_numpy(), ref[c].to_numpy()) for c in keys + cols)
        mism += 0 if same else 1
    return ref[keys + cols], mism


# ----------------------------------------------------------------------------- Task 1 / 2
def case_matrices(g):
    """For one regime x group-set: unique-case indexing and trial x case sparse matrices."""
    uc, cidx = np.unique(g.case_id.to_numpy(), return_inverse=True)
    trials, tidx = np.unique(g.trial.to_numpy(), return_inverse=True)
    T, N = len(trials), len(uc)
    y_case = np.zeros(N)
    y_case[cidx] = g.y.to_numpy()
    cnt = np.bincount(cidx, minlength=N).astype(float)
    pbar = np.bincount(cidx, weights=g.p.to_numpy(), minlength=N) / cnt
    return uc, cidx, tidx, T, N, y_case, cnt, pbar


def reference_sim(g, sims, rng):
    """Case-level reference: one Bernoulli(pbar_c) label per unique case shared across trials.
    Returns sims-array of trial-mean positive count, trial-mean O/E ratio, and analytic variance of the trial-mean count."""
    uc, cidx, tidx, T, N, y_case, cnt, pbar = case_matrices(g)
    p, y = g.p.to_numpy(), g.y.to_numpy()
    E_t = np.bincount(tidx, weights=p, minlength=T)
    O_t = np.bincount(tidx, weights=y, minlength=T)
    f = cnt / T                                   # share of trials that alert the case
    w_ratio = np.bincount(cidx, weights=1.0 / (T * E_t[tidx]), minlength=N)  # sum_t 1/(T E_t) over trials alerting the case
    mean_cnt_sims, mean_ratio_sims = [], []
    for s in range(0, sims, 500):
        Y = (rng.random((min(500, sims - s), N)) < pbar[None, :]).astype(float)
        mean_cnt_sims.append(Y @ f)
        mean_ratio_sims.append(Y @ w_ratio)
    var_cluster = float((f ** 2 * pbar * (1 - pbar)).sum())
    return (np.concatenate(mean_cnt_sims), np.concatenate(mean_ratio_sims), var_cluster, O_t, E_t, uc, cidx, tidx, T, N,
            y_case, pbar, f)


def alerted_tables(C, whole, B, sims, rng):
    trial_rows, audit_rows, bin_rows = [], [], []
    for (ar, lam), reg in C.groupby(REG, sort=True):
        for gname, gsel in [(0, reg.group == 0), (1, reg.group == 1), ("all", reg.group >= 0)]:
            g = reg[gsel]
            # ---- per-trial rows (Task 1)
            per_trial = []
            for t, f in g.groupby("trial", sort=True):
                st = cal_stats(f.y, f.p)
                row = {"row_type": "trial", "alert_rate": ar, "lambda": lam, "group": gname, "trial": t, **st,
                       "unique_cases": len(f)}
                if gname != "all":
                    w = whole[(whole.alert_rate == ar) & (whole["lambda"] == lam) & (whole.trial == t) & (whole.group == gname)]
                    row.update({"wholetest_n": int(w.n.iloc[0]), "wholetest_ece10": float(w.ece.iloc[0]),
                                "wholetest_brier": float(w.brier.iloc[0])})
                per_trial.append(row)
            trial_rows += per_trial
            pt = pd.DataFrame(per_trial)
            # ---- case-level (cluster-aware) objects
            (cnt_sims, ratio_sims, var_cl, O_t, E_t, uc, cidx, tidx, T, N, y_case, pbar, f_share) = reference_sim(g, sims, rng)
            obs_mean_cnt, exp_mean_cnt = O_t.mean(), E_t.mean()
            obs_mean_ratio = float((O_t / E_t).mean())
            ref_sd_single = float(np.sqrt(pt.var_ref).mean())
            # case-cluster bootstrap CI for the trial-mean ratio and the absolute error
            Ay = sp.csr_matrix((g.y.to_numpy(), (tidx, cidx)), shape=(T, N))
            Ap = sp.csr_matrix((g.p.to_numpy(), (tidx, cidx)), shape=(T, N))
            boot_ratio, boot_abs = [], []
            for s in range(0, B, 250):
                m = rng.multinomial(N, np.full(N, 1.0 / N), size=min(250, B - s)).T.astype(float)
                num, den = Ay @ m, Ap @ m
                nn = np.asarray(sp.csr_matrix((np.ones(len(cidx)), (tidx, cidx)), shape=(T, N)) @ m)
                boot_ratio.append((num / den).mean(axis=0))
                boot_abs.append((num / nn - den / nn).mean(axis=0))
            boot_ratio, boot_abs = np.concatenate(boot_ratio), np.concatenate(boot_abs)
            q = lambda a: np.quantile(a, [0.025, 0.975])  # noqa: E731
            z_cl = (obs_mean_cnt - exp_mean_cnt) / np.sqrt(var_cl)
            pct = float((ratio_sims <= obs_mean_ratio).mean())
            p_sim = float(min(1.0, 2 * min((ratio_sims <= obs_mean_ratio).mean(), (ratio_sims >= obs_mean_ratio).mean())))
            p_sim = max(p_sim, 2.0 / (len(ratio_sims) + 1))
            z_tr = pt.z_ref.to_numpy()
            audit_rows.append({
                "alert_rate": ar, "lambda": lam, "group": gname, "trials": T, "unique_cases_union": N,
                "mean_alerted_per_trial": pt.n.mean(), "case_reuse_share_of_instances": 1 - N / len(g),
                "mean_obs_pos": obs_mean_cnt, "mean_exp_pos": exp_mean_cnt,
                "trial_mean_ratio_obs_over_exp": obs_mean_ratio,
                "ratio_cluster_boot_lo": q(boot_ratio)[0], "ratio_cluster_boot_hi": q(boot_ratio)[1],
                "rel_excess_pct": 100 * (obs_mean_ratio - 1),
                "count_excess_obs_minus_exp": obs_mean_cnt - exp_mean_cnt,
                "abs_error_pp_prev_minus_meanpred": float(100 * np.mean(pt.abs_error_pp / 100)),
                "abs_error_pp_cluster_boot_lo": 100 * q(boot_abs)[0], "abs_error_pp_cluster_boot_hi": 100 * q(boot_abs)[1],
                "ref_sd_count_single_trial_mean": ref_sd_single,
                "ref_sd_count_trial_mean_cluster_analytic": float(np.sqrt(var_cl)),
                "ref_sd_count_trial_mean_cluster_sim": float(cnt_sims.std(ddof=1)),
                "z_trial_mean_count_cluster": float(z_cl),
                "ref_ratio_sim_mean": float(ratio_sims.mean()), "ref_ratio_sim_q025": q(ratio_sims)[0],
                "ref_ratio_sim_q975": q(ratio_sims)[1], "obs_ratio_ref_percentile": pct,
                "p_sim_two_sided_cluster": p_sim, "sims": len(ratio_sims),
                "naive_trial_z_mean": float(z_tr.mean()), "naive_trial_z_sd": float(z_tr.std(ddof=1)),
                "naive_share_abs_z_gt_1.96": float((np.abs(z_tr) > 1.96).mean()),
                "naive_share_exact_p_lt_0.05": float((pt.p_exact_midp < 0.05).mean()),
                "trial_ratio_min": float(pt.ratio_obs_over_exp.min()), "trial_ratio_max": float(pt.ratio_obs_over_exp.max()),
                "ece10_trial_mean": pt.ece10.mean(), "brier_trial_mean": pt.brier.mean(),
                "recal_slope_trial_mean": pt.recal_slope.mean(), "citl_intercept_trial_mean": pt.citl_intercept.mean(),
                "wholetest_ece10_trial_mean": pt.get("wholetest_ece10", pd.Series([np.nan])).mean(),
                "wholetest_brier_trial_mean": pt.get("wholetest_brier", pd.Series([np.nan])).mean()})
            # ---- risk bins: quantile bins of the pooled p (label-free edges), cluster bootstrap
            if gname != "all":
                edges = np.unique(np.quantile(g.p, [0, .2, .4, .6, .8, .95, 1.0]))
                b = np.minimum(np.searchsorted(edges, g.p.to_numpy(), side="right") - 1, len(edges) - 2)
                nb = len(edges) - 1
                bb = cluster_boot_ratio(cidx, g.y.to_numpy(), g.p.to_numpy(), b, nb, N, B, rng)
                for k in range(nb):
                    sel = b == k
                    O, E = g.y.to_numpy()[sel].sum(), g.p.to_numpy()[sel].sum()
                    n_inst = int(sel.sum())
                    bin_rows.append({"alert_rate": ar, "lambda": lam, "group": gname, "bin": k, "p_lo": edges[k],
                                     "p_hi": edges[k + 1], "instances": n_inst, "unique_cases": int(len(np.unique(cidx[sel]))),
                                     "obs_pos": O, "exp_pos": E, "ratio": O / E, "diff_per_instance_pp": 100 * (O - E) / n_inst,
                                     "ratio_cluster_boot_lo": np.nanquantile(bb[k], .025), "ratio_cluster_boot_hi": np.nanquantile(bb[k], .975),
                                     "sample_size_ok": bool(E >= 30 and n_inst >= 100)})
    return pd.DataFrame(trial_rows), pd.DataFrame(audit_rows), pd.DataFrame(bin_rows)


def summarise_trial_rows(tr):
    """Regime x group summary rows (descriptive; Student-t interval over the 25 NON-independent trials, as in the saved audits)."""
    rows = []
    for key, f in tr.groupby(REG + ["group"], sort=True):
        r = {"row_type": "regime_group_trial_mean", **dict(zip(REG + ["group"], key)), "trial": np.nan, "unique_cases": np.nan}
        for c in ["n", "obs_pos", "exp_pos", "ratio_obs_over_exp", "diff_obs_minus_exp", "prevalence", "mean_pred",
                  "abs_error_pp", "var_ref", "z_ref", "brier", "brier_const_prev", "brier_skill_vs_const_prev",
                  "brier_reliability_10bin", "ece10", "citl_intercept", "recal_intercept", "recal_slope", "wholetest_n",
                  "wholetest_ece10", "wholetest_brier"]:
            if c in f:
                r[c] = f[c].mean()
        for c in ["ratio_obs_over_exp", "ece10", "brier"]:
            r[c + "_ci95_half_trials_not_independent"] = confidence_interval(f[c])["ci95_half"]
        r["p_exact_midp"] = np.nan
        rows.append(r)
    return pd.DataFrame(rows)


# ----------------------------------------------------------------------------- Task 3
def cell_table(D_m):
    """Per (trial,batch,group) F0 quantities for one method-regime frame (vectorised)."""
    bk = D_m.trial.to_numpy() * 100 + D_m.batch.to_numpy()
    cell = bk * 2 + D_m.group.to_numpy()
    uc, inv = np.unique(cell, return_inverse=True)
    y, p, fn, d = (D_m[c].to_numpy(float) for c in ["y", "p", "fn", "decision"])
    bc = lambda w: np.bincount(inv, weights=w, minlength=len(uc))  # noqa: E731
    T = pd.DataFrame({"cell": uc, "trial": uc // 2 // 100, "batch": (uc // 2) % 100, "group": uc % 2,
                      "n": bc(np.ones(len(y))), "mass": bc(p), "P": bc(y), "ETP": bc(p * (1 - fn)),
                      "YE": bc(y * (1 - fn)), "TP": bc(y * d)})
    return T, inv


def batch_stats(T):
    T = T.copy()
    T["eligible"] = T.mass >= MIN_MASS
    with np.errstate(invalid="ignore", divide="ignore"):
        T["exp_tpr"] = T.ETP / np.maximum(T.mass, DELTA)
        T["tpr_y"] = T.YE / T.P
        T["tpr_obs"] = T.TP / T.P
    return T


def wide_batches(T):
    a, b = T[T.group == 0].set_index(["trial", "batch"]), T[T.group == 1].set_index(["trial", "batch"])
    j = a.join(b, lsuffix="0", rsuffix="1", how="inner")
    inc = (j.eligible0 & j.eligible1 & (j.P0 > 0) & (j.P1 > 0))
    j = j[inc].copy()
    j["s_exp"], j["s_y"], j["s_obs"] = (j.exp_tpr0 - j.exp_tpr1), (j.tpr_y0 - j.tpr_y1), (j.tpr_obs0 - j.tpr_obs1)
    j["eo_exp"], j["eo_y"], j["eo_obs"] = j.s_exp.abs(), j.s_y.abs(), j.s_obs.abs()
    return j.reset_index()


def corr(x, y):
    keep = np.isfinite(x) & np.isfinite(y)
    if keep.sum() < 3 or np.ptp(x[keep]) == 0 or np.ptp(y[keep]) == 0:
        return np.nan, np.nan
    return stats.pearsonr(x[keep], y[keep]).statistic, stats.spearmanr(x[keep], y[keep]).statistic


def eo_stats(j):
    pe, se = corr(j.eo_exp.to_numpy(), j.eo_obs.to_numpy())
    return {"n_batches": len(j), "mean_s_exp": j.s_exp.mean(), "mean_s_y": j.s_y.mean(), "mean_s_obs": j.s_obs.mean(),
            "mean_bias_total": (j.s_obs - j.s_exp).mean(), "mean_label_effect": (j.s_y - j.s_exp).mean(),
            "mean_decision_effect": (j.s_obs - j.s_y).mean(), "mean_eo_exp": j.eo_exp.mean(), "mean_eo_y": j.eo_y.mean(),
            "mean_eo_obs": j.eo_obs.mean(), "pearson_eoexp_eoobs": pe, "spearman_eoexp_eoobs": se}


def simulate_eo(D_m, j_obs_keys, pbar_by_case, scale, reps, seed, rng):
    """Shared-case reference simulation for one method-regime frame. Labels Bern(min(1, scale_g * pbar_c)) shared across trials,
    decision | label from CRN uniforms keyed by (case, worker, rep). Returns per-rep EO statistics."""
    cid, grp = D_m.case_id.to_numpy(), D_m.group.to_numpy()
    uc, inv_case = np.unique(cid, return_inverse=True)
    pb = np.zeros(len(uc)); pb[inv_case] = pbar_by_case.reindex(cid).to_numpy()
    cgrp = np.zeros(len(uc), int); cgrp[inv_case] = grp
    pb = np.minimum(1.0, pb * np.where(cgrp == 0, scale[0], scale[1]))
    cell = (D_m.trial.to_numpy() * 100 + D_m.batch.to_numpy()) * 2 + grp
    ucell, ci = np.unique(cell, return_inverse=True)
    p, fn, w = D_m.p.to_numpy(float), D_m.fn.to_numpy(float), D_m.worker.to_numpy()
    nc = len(ucell)
    mass, ETP = np.bincount(ci, weights=p, minlength=nc), np.bincount(ci, weights=p * (1 - fn), minlength=nc)
    exp_tpr = ETP / np.maximum(mass, DELTA)
    tr, ba, gr = ucell // 2 // 100, (ucell // 2) % 100, ucell % 2
    obs_cell = pd.DataFrame({"trial": tr, "batch": ba, "group": gr, "i": np.arange(nc)})
    pairs = obs_cell[obs_cell.group == 0].merge(obs_cell[obs_cell.group == 1], on=["trial", "batch"], suffixes=("0", "1"))
    i0, i1 = pairs.i0.to_numpy(), pairs.i1.to_numpy()
    ok = (mass[i0] >= MIN_MASS) & (mass[i1] >= MIN_MASS)
    i0, i1 = i0[ok], i1[ok]
    U = uniform(seed, 0, cid, w, reps)            # (instances, reps) CRN uniforms keyed by (case, worker, rep)
    out = []
    for r in range(reps):
        y = (rng.random(len(uc)) < pb).astype(float)[inv_case]
        hit = (U[:, r] < (1 - fn)).astype(float)
        P = np.bincount(ci, weights=y, minlength=nc)
        YE = np.bincount(ci, weights=y * (1 - fn), minlength=nc)
        TP = np.bincount(ci, weights=y * hit, minlength=nc)
        keep = (P[i0] > 0) & (P[i1] > 0)
        a, b = i0[keep], i1[keep]
        s_obs = TP[a] / P[a] - TP[b] / P[b]
        s_y = YE[a] / P[a] - YE[b] / P[b]
        s_exp = exp_tpr[a] - exp_tpr[b]
        pe, sp_ = corr(np.abs(s_exp), np.abs(s_obs))
        out.append({"mean_bias_total": (s_obs - s_exp).mean(), "mean_label_effect": (s_y - s_exp).mean(),
                    "mean_decision_effect": (s_obs - s_y).mean(), "mean_eo_obs": np.abs(s_obs).mean(),
                    "pearson_eoexp_eoobs": pe, "spearman_eoexp_eoobs": sp_, "pos_total": P.sum()})
    return pd.DataFrame(out)


def human_fn_table(D, B, rng):
    """Observed misses vs sum of estimated FN among observed positives routed to humans (worker>0), by method/regime/group,
    plus FN-estimate bins (selection / winner's-curse check). Case-cluster bootstrap for ratios."""
    pos = D[(D.y == 1)].copy()
    pos["hum"] = pos.worker > 0
    pos["miss"] = (pos.decision == 0).astype(float)
    mach = pos[~pos.hum]
    rows = []
    for key, f in pos[pos.hum].groupby(REG + ["method", "group"], sort=True):
        uc, cidx = np.unique(f.case_id.to_numpy(), return_inverse=True)
        bb = cluster_boot_ratio(cidx, f.miss.to_numpy(), f.fn.to_numpy(), np.zeros(len(f), int), 1, len(uc), B, rng)[0]
        e = f.fn.sum()
        rows.append({**dict(zip(REG + ["method", "group"], key)), "human_positive_instances": len(f), "observed_misses": f.miss.sum(),
                     "expected_misses_sum_fn": e, "var_ref": (f.fn * (1 - f.fn)).sum(),
                     "ratio_obs_over_exp": f.miss.sum() / e if e > 0 else np.nan,
                     "ratio_cluster_boot_lo": np.nanquantile(bb, .025), "ratio_cluster_boot_hi": np.nanquantile(bb, .975),
                     "miss_rate_obs": f.miss.mean(), "miss_rate_exp": f.fn.mean(),
                     "abs_excess_pp": 100 * (f.miss.mean() - f.fn.mean())})
    machine = {"machine_positive_instances": len(mach), "machine_misses": float(mach.miss.sum()),
               "machine_expected_misses": float(mach.fn.sum())}
    # FN-estimate bins pooled over regimes, per method class (FairDefer/DeCCaF/Random/other), human positives only
    hum = pos[pos.hum]
    edges = [0, 0.02, 0.05, 0.10, 0.20, 0.40, 1.0]
    binrows = []
    for method, f in hum.groupby("method", sort=True):
        k = np.minimum(np.searchsorted(edges, f.fn.to_numpy(), side="right") - 1, len(edges) - 2)
        uc, cidx = np.unique(f.case_id.to_numpy(), return_inverse=True)
        nb = len(edges) - 1
        with np.errstate(invalid="ignore", divide="ignore"):
            bb = cluster_boot_ratio(cidx, f.miss.to_numpy(), f.fn.to_numpy(), k, nb, len(uc), B, rng)
        for b in range(nb):
            s = k == b
            if s.sum() == 0:
                continue
            ff = f[s]
            binrows.append({"method": method, "fn_lo": edges[b], "fn_hi": edges[b + 1], "human_positive_instances": int(s.sum()),
                            "observed_misses": float(ff.miss.sum()), "expected_misses": float(ff.fn.sum()),
                            "ratio_obs_over_exp": float(ff.miss.sum() / max(ff.fn.sum(), 1e-12)),
                            "ratio_cluster_boot_lo": float(np.nanquantile(bb[b], .025)),
                            "ratio_cluster_boot_hi": float(np.nanquantile(bb[b], .975)),
                            "unique_cases": int(ff.case_id.nunique()), "sample_size_ok": bool(ff.fn.sum() >= 10)})
    return pd.DataFrame(rows), machine, pd.DataFrame(binrows)


# ----------------------------------------------------------------------------- main
def run(results, out, B, sims, eo_reps, limit):
    results, out = Path(results), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = json.loads((results / "audit/main_results_manifest.json").read_text())
    integrity = {}
    try:
        from eo_reconciliation import accepted_evidence
        accepted_evidence(results)
        integrity["accepted_evidence_seal"] = "verified"
    except Exception as exc:
        integrity["accepted_evidence_seal"] = f"NOT VERIFIED: {type(exc).__name__}: {exc}"
    if limit:
        manifest = {**manifest, "scenarios": manifest["scenarios"][:limit]}
    D, nver = load_assignments(results, manifest)
    C, mism = build_cases(D)
    assert mism == 0 or limit, "alerted case tables differ across methods"
    seedseq = np.random.SeedSequence([BASE_SEED, zlib.crc32(b"calibration_audit")])
    rng = np.random.default_rng(seedseq)

    cal_g = pd.read_csv(results / "audit/prediction_validation/calibration_group_trials.csv")
    whole = cal_g[(cal_g.grouping == "age") & (cal_g.scope == "all_test")].rename(columns={"lambda": "lambda"})
    saved_alert = cal_g[(cal_g.grouping == "age") & (cal_g.scope == "alerts")]

    trial_rows, audit, bins = alerted_tables(C, whole, B, sims, rng)
    summary = summarise_trial_rows(trial_rows)
    by_group = pd.concat([trial_rows, summary], ignore_index=True)
    by_group.to_csv(out / "alerted_calibration_by_group.csv", index=False)
    audit.to_csv(out / "positive_mass_audit.csv", index=False)
    bins.to_csv(out / "calibration_by_risk_bin.csv", index=False)

    # ---- numerical checks
    checks = []
    def chk(name, ok, detail):
        checks.append({"check": name, "passed": bool(ok), "detail": detail})
    chk("assignment_parquet_hashes_match_manifest", nver == len(manifest["scenarios"]), f"{nver} files")
    chk("alerted_case_table_identical_across_8_methods", mism == 0, f"mismatching methods: {mism}")
    m = trial_rows[trial_rows.group != "all"].merge(saved_alert, left_on=REG + ["trial", "group"],
                                                    right_on=["alert_rate", "lambda", "trial", "group"], suffixes=("", "_saved"))
    chk("ece_reproduces_saved_alerted_ece", (m.ece10 - m.ece).abs().max() < 1e-9 and len(m) == 300,
        f"max abs diff {float((m.ece10 - m.ece).abs().max()):.2e} over {len(m)} rows")
    chk("brier_reproduces_saved_alerted_brier", (m.brier - m.brier_saved).abs().max() < 1e-9,
        f"max abs diff {float((m.brier - m.brier_saved).abs().max()):.2e}")
    chk("alerted_n_matches_saved_n", (m.n - m.n_saved).abs().max() == 0, f"max abs diff {float((m.n - m.n_saved).abs().max())}")
    gm = pd.read_csv(ORIG / "eo_positive_counts.csv")
    ours = D[D.method == "DeCCaF"].groupby(REG + ["trial", "group"]).agg(P=("y", "sum"), E=("p", "sum")).reset_index()
    theirs = gm[gm.method == "DeCCaF"].groupby(REG + ["trial", "group"]).agg(P=("positive_n", "sum"), E=("expected_positive_mass", "sum")).reset_index()
    jj = ours.merge(theirs, on=REG + ["trial", "group"], suffixes=("", "_s"))
    # saved table only lists batches in the stream; compare where all batches present
    chk("positive_counts_match_saved_eo_positive_counts", (jj.P - jj.P_s).abs().max() == 0 and (jj.E - jj.E_s).abs().max() < 1e-8 and len(jj) == 300,
        f"max |dP| {float((jj.P - jj.P_s).abs().max())}, max |dE| {float((jj.E - jj.E_s).abs().max()):.2e}, rows {len(jj)}")

    # ---- Task 3: EO decomposition, shared-case reference, scale invariance, human-FN audit
    dec_rows, sim_rows, inv_rows, obs_cmp = [], [], [], []
    pbar_cache = {}
    for (ar, lam), reg in D.groupby(REG, sort=True):
        c = reg[reg.method == "OC"]
        pbar_cache[(ar, lam)] = c.groupby("case_id").p.mean()
    prior = pd.read_csv(ORIG / "eo_observed_vs_bootstrap.csv")
    prior = prior[(prior.level == "batch") & (prior.variant == "full") & (prior.metric == "pearson_expected_vs_realised")]
    prior_saved = pd.read_csv(ORIG / "eo_positive_counts.csv")
    for (ar, lam, method), Dm in D.groupby(REG + ["method"], sort=True):
        T, inv = cell_table(Dm)
        T = batch_stats(T)
        j = wide_batches(T)
        st = eo_stats(j)
        per_trial = j.groupby("trial").apply(lambda f: pd.Series({"b": (f.s_obs - f.s_exp).mean(), "l": (f.s_y - f.s_exp).mean(),
                                                                  "d": (f.s_obs - f.s_y).mean()}), include_groups=False)
        row = {"alert_rate": ar, "lambda": lam, "method": method, **st}
        for k, nm in [("b", "bias_total"), ("l", "label_effect"), ("d", "decision_effect")]:
            row[f"{nm}_trial_ci95_half_not_independent"] = confidence_interval(per_trial[k])["ci95_half"]
        dec_rows.append(row)
        # check F0 expected tpr vs saved (where saved)
        if method == "DeCCaF":
            s = prior_saved[(prior_saved.alert_rate == ar) & (prior_saved["lambda"] == lam) & (prior_saved.method == method)]
            mm = T.merge(s, on=["trial", "batch", "group"])
            chk(f"F0_expected_tpr_matches_saved_{ar}_{lam}", (mm.exp_tpr - mm.expected_tpr).abs().max() < 1e-9 and len(mm) == len(T),
                f"max diff {float((mm.exp_tpr - mm.expected_tpr).abs().max()):.2e}, rows {len(mm)}")
        # scale invariance (analytic) check on this frame: rescale p by 0.7 in group 0 and 0.8 in group 1 (hypothetical, no routing)
        if method == "FairDefer-0.05":
            p2 = Dm.p.to_numpy() * np.where(Dm.group.to_numpy() == 0, 0.7, 0.8)
            fn = Dm.fn.to_numpy()
            ETP2 = np.bincount(inv, weights=p2 * (1 - fn), minlength=len(T))
            mass2 = np.bincount(inv, weights=p2, minlength=len(T))
            e2 = ETP2 / np.maximum(mass2, DELTA)
            sel = (T.mass.to_numpy() * np.where(T.group.to_numpy() == 0, 0.7, 0.8) >= DELTA)
            inv_rows.append({"alert_rate": ar, "lambda": lam, "method": method,
                             "max_abs_change_in_group_expected_tpr": float(np.abs(e2 - T.exp_tpr.to_numpy())[sel & (T.mass.to_numpy() >= MIN_MASS)].max()),
                             "cells": int(sel.sum())})
        # shared-case reference simulations (focus methods only)
        if method in FOCUS:
            g = {k: float(v) for k, v in zip(["g0", "g1"], [1.0, 1.0])}
            case_pos = Dm.groupby("case_id").agg(y=("y", "first"), grp=("group", "first"))
            unit_ratio = {gg: case_pos[case_pos.grp == gg].y.sum() / pbar_cache[(ar, lam)][case_pos[case_pos.grp == gg].index].sum()
                          for gg in (0, 1)}
            for variant, scale in [("calibrated_reference", (1.0, 1.0)),
                                   ("stress_test_group_scaled_to_observed_ratio", (unit_ratio[0], unit_ratio[1]))]:
                sim = simulate_eo(Dm, None, pbar_cache[(ar, lam)], scale, eo_reps, BASE_SEED, rng)
                for metric in ["mean_bias_total", "mean_label_effect", "mean_decision_effect", "mean_eo_obs", "pearson_eoexp_eoobs",
                               "spearman_eoexp_eoobs"]:
                    r = sim[metric].dropna().to_numpy()
                    obs = st[metric]
                    lo, hi = (r <= obs).mean(), (r >= obs).mean()
                    sim_rows.append({"alert_rate": ar, "lambda": lam, "method": method, "variant": variant,
                                     "scale_g0": scale[0], "scale_g1": scale[1], "metric": metric, "observed": obs,
                                     "ref_mean": r.mean(), "ref_sd": r.std(ddof=1), "ref_q025": np.quantile(r, .025),
                                     "ref_q975": np.quantile(r, .975), "obs_percentile": lo,
                                     "p_two_sided": max(min(1.0, 2 * min(lo, hi)), 2.0 / (len(r) + 1)), "reps": len(r),
                                     "outside_95_band": bool(obs < np.quantile(r, .025) or obs > np.quantile(r, .975))})
            # check observed Pearson against prior bootstrap output
            pv = prior[(prior.alert_rate == ar) & (prior["lambda"] == lam) & (prior.method == method)]
            if len(pv):
                obs_cmp.append(abs(float(pv.observed.iloc[0]) - st["pearson_eoexp_eoobs"]))
    chk("observed_batch_pearson_matches_prior_bootstrap_table", len(obs_cmp) > 0 and max(obs_cmp) < 1e-9,
        f"max abs diff {max(obs_cmp) if obs_cmp else 'n/a'} over {len(obs_cmp)} strata")
    dec = pd.DataFrame(dec_rows)
    simdf = pd.DataFrame(sim_rows)
    inv_df = pd.DataFrame(inv_rows)
    chk("F0_expected_tpr_scale_invariant", len(inv_df) > 0 and inv_df.max_abs_change_in_group_expected_tpr.max() < 1e-9,
        f"max abs change {float(inv_df.max_abs_change_in_group_expected_tpr.max()):.2e}")
    dec.to_csv(out / "eo_decomposition_by_regime_method.csv", index=False)
    simdf.to_csv(out / "eo_shared_case_reference.csv", index=False)
    inv_df.to_csv(out / "scale_invariance_check.csv", index=False)
    hum, machine, fnbins = human_fn_table(D, B, rng)
    hum.to_csv(out / "human_fn_audit.csv", index=False)
    fnbins.to_csv(out / "human_fn_by_estimate_bin.csv", index=False)
    mach_all = D[D.worker == 0]
    chk("machine_route_is_deterministic_fn_in_{0,1}_and_matches_decision",
        bool(mach_all.fn.isin([0.0, 1.0]).all() and np.array_equal(mach_all.decision.to_numpy(), (1 - mach_all.fn).to_numpy().astype(int))),
        json.dumps(machine))
    chk("all_probabilities_in_unit_interval", bool(((D.p >= 0) & (D.p <= 1) & (D.fn >= 0) & (D.fn <= 1)).all()), "p_hat and estimated_fn")
    pd.DataFrame(checks).to_csv(out / "numerical_checks.csv", index=False)

    prov = {"analysis_status": "NEW rebuttal analysis (not a sealed/published result)", "created_utc": datetime.now(timezone.utc).isoformat(),
            "base_seed": BASE_SEED, "cluster_bootstrap_reps": B, "case_level_reference_sims": sims, "eo_reference_reps": eo_reps,
            "limit": limit, "integrity": integrity, "all_numerical_checks_passed": bool(pd.DataFrame(checks).passed.all()),
            "assignments_verified": nver,
            "input_sha256": {p: sha(results / p) for p in ["audit/main_results_manifest.json",
                                                           "audit/prediction_validation/calibration_group_trials.csv"]} |
                            {str(ORIG / p): sha(ORIG / p) for p in ["eo_positive_counts.csv", "eo_observed_vs_bootstrap.csv"]},
            "source_sha256": {f: sha(HERE / f) for f in ["eo_calibration_audit.py", "eo_conditional_core.py"]},
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}}
    (out / "calibration_audit_provenance.json").write_text(json.dumps(prov, indent=2, sort_keys=True))
    print(pd.DataFrame(checks).to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--sims", type=int, default=5000)
    ap.add_argument("--eo-reps", type=int, default=200)
    ap.add_argument("--limit", type=int, default=None)
    a = ap.parse_args()
    run(a.results, a.out, a.boot, a.sims, a.eo_reps, a.limit)
