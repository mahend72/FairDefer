"""Held-out evaluation is separate from routing inputs."""
import numpy as np
from scipy import stats
from .routing import expected_tpr


def gap(values):
    values = np.asarray(values, float)
    return float(np.ptp(values)) if len(values) >= 2 and np.isfinite(values).all() else float("nan")


def evaluate(y, decisions, assignment, groups, p, fn, lam, delta=1, min_mass=5):
    y, groups = np.asarray(y), np.asarray(groups)
    pred = decisions[np.arange(len(y)), assignment]
    c = lam * ((y == 0) & (pred == 1)) + ((y == 1) & (pred == 0))
    d = assignment > 0
    tprs, dr, cr, concentrations, cap_concentrations = [], [], [], [], []
    per_group = {}
    for g in np.unique(groups):
        mask = groups == g
        positives = mask & (y == 1)
        tpr = float(pred[positives].mean()) if positives.any() else float("nan")
        counts = np.bincount(assignment[mask], minlength=decisions.shape[1])[1:]
        # No human referrals: concentration is undefined, not spuriously perfect.
        concentration = float(counts.max(initial=0) / counts.sum()) if counts.sum() else float("nan")
        tprs.append(tpr)
        dr.append(float(d[mask].mean()))
        cr.append(float(c[mask].mean()))
        concentrations.append(concentration)
        cap_concentrations.append(float(counts.max(initial=0) / mask.sum()))
        per_group[int(g)] = {"n": int(mask.sum()), "positive_n": int(positives.sum()),
                             "tpr": tpr, "deferral_rate": dr[-1], "cost": cr[-1]}
    expected = expected_tpr(np.asarray(p), 1 - fn, assignment, groups, delta, min_mass)
    eg = [v["tpr"] for v in expected.values() if v["eligible"]]
    eligible_realised = [per_group[g]["tpr"] for g, v in expected.items() if v["eligible"]]
    finite_conc = [v for v in concentrations if np.isfinite(v)]
    return {"cost_per100": float(100 * c.mean()), "delta_eo": gap(tprs),
            "delta_def": gap(dr), "delta_cost": gap(cr),
            "delta_conc": max(finite_conc) if finite_conc else float("nan"),
            "concentration_all_cases": max(cap_concentrations),
            "expected_eo": gap(eg), "realised_eo": gap(eligible_realised),
            "deferral_rate": float(d.mean()), "fraud_prevalence": float(y.mean()),
            "n": len(y)}


def calibration(y, p, bins=10):
    y, p = np.asarray(y), np.asarray(p)
    if not len(y):
        return {"n": 0, "ece": float("nan"), "brier": float("nan")}
    idx = np.minimum((p * bins).astype(int), bins - 1)
    ece = sum(np.mean(idx == b) * abs(p[idx == b].mean() - y[idx == b].mean())
              for b in range(bins) if np.any(idx == b))
    return {"n": len(y), "ece": float(ece), "brier": float(np.mean((p - y) ** 2))}


def confidence_interval(x):
    x = np.asarray(x, float)
    finite = x[np.isfinite(x)]
    n = len(finite)
    mean = float(finite.mean()) if n else float("nan")
    half = float(stats.t.ppf(0.975, n - 1) * stats.sem(finite)) if n > 1 else float("nan")
    return {"mean": mean, "ci95_half": half, "n": n, "missing_n": len(x) - n}


def correlations(expected, realised):
    x, y = np.asarray(expected), np.asarray(realised)
    keep = np.isfinite(x) & np.isfinite(y)
    x, y = x[keep], y[keep]
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return {"n": len(x), "pearson": float("nan"), "spearman": float("nan")}
    return {"n": len(x), "pearson": float(stats.pearsonr(x, y).statistic),
            "spearman": float(stats.spearmanr(x, y).statistic)}
