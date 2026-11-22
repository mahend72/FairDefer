"""Parametric-bootstrap primitives for the EO finite-sample analysis (rebuttal, NEW analysis).

Pure functions only: no file I/O, no routing, no model fitting. Assignments are
FIXED; only labels/worker decisions are resampled from the saved surrogate
(p_hat, estimated_fn, estimated_fp of the selected worker).

Definitions reused from src/fairdefer (metrics.evaluate / routing.expected_tpr):
  eligibility: group expected positive mass sum(p_hat) >= min_mass (5)
  expected TPR: sum(p_hat*(1-fn)) / max(mass, delta) (delta = 1)
  EO gap: max - min over eligible groups.
"""
import numpy as np
from scipy import stats

MODES = ("full", "decision_only")  # full: Y~Bern(p) then D|Y; decision_only: observed Y, D|Y
MODE_ID = {"full": 0, "decision_only": 1}


def group_masks(groups):
    ids = np.unique(groups)
    return ids, (groups[None, :] == ids[:, None]).astype(np.float32)


def eligible_groups(p, groups, min_mass=5.0):
    ids = np.unique(groups)
    mass = np.array([p[groups == g].sum() for g in ids])
    return ids, mass, mass >= min_mass


def simulate_counts(p, fn, groups, labels, rng, reps, mode):
    """Return (ids, P, TP): per-group positive and true-positive counts, shape (G, reps)."""
    p, fn = np.asarray(p, float), np.asarray(fn, float)
    for x in (p, fn):
        if not np.isfinite(x).all() or (x < 0).any() or (x > 1).any():
            raise ValueError("probabilities must be finite in [0,1]")
    ids, M = group_masks(np.asarray(groups))
    u = rng.random((len(p), reps), dtype=np.float32)
    if mode == "full":
        a = (p * (1 - fn)).astype(np.float32)[:, None]    # P(Y=1, D=1)
        b = (p).astype(np.float32)[:, None]                # P(Y=1)
        tp = (u < a).astype(np.float32)
        pos = (u < b).astype(np.float32)
        # same uniform for both is valid: Y=1 iff u<p; D=1|Y=1 iff u<p(1-fn) (i.e. u/p<1-fn)
    elif mode == "decision_only":
        y = np.asarray(labels).astype(np.float32)[:, None]
        tp = ((u < (1 - fn).astype(np.float32)[:, None]) * y).astype(np.float32)
        pos = np.broadcast_to(y, tp.shape)
    else:
        raise ValueError(mode)
    return ids, M @ pos, M @ tp


def gaps_from_counts(P, TP, eligible):
    """Realised abs EO gap and signed (first-minus-second eligible group) TPR diff per replicate.

    NaN where an eligible group has zero positives (undefined, as in the original eligibility rule).
    """
    P, TP = np.asarray(P, float), np.asarray(TP, float)
    el = np.flatnonzero(eligible)
    reps = P.shape[1]
    if len(el) < 2:
        return np.full(reps, np.nan), np.full(reps, np.nan), np.ones(reps, bool)
    with np.errstate(invalid="ignore", divide="ignore"):
        tpr = TP[el] / P[el]
    undefined = (P[el] == 0).any(axis=0)
    tpr[:, undefined] = np.nan
    absgap = tpr.max(axis=0) - tpr.min(axis=0)
    signed = tpr[0] - tpr[1] if len(el) == 2 else np.full(reps, np.nan)
    return absgap, signed, undefined


def _masked_pearson(x, B):
    """Pearson of fixed x with each column of B, ignoring NaN per column."""
    w = np.isfinite(B)
    Bz = np.where(w, B, 0.0)
    n = w.sum(0)
    xm = w * x[:, None]
    mx = xm.sum(0) / np.maximum(n, 1)
    my = Bz.sum(0) / np.maximum(n, 1)
    dx = (x[:, None] - mx) * w
    dy = (Bz - my) * w
    den = np.sqrt((dx ** 2).sum(0) * (dy ** 2).sum(0))
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (dx * dy).sum(0) / den
    r[(n < 3) | (den == 0)] = np.nan
    return r


def _spearman_cols(x, B):
    out = np.full(B.shape[1], np.nan)
    for j in range(B.shape[1]):
        keep = np.isfinite(B[:, j])
        if keep.sum() >= 3 and np.ptp(x[keep]) > 0 and np.ptp(B[keep, j]) > 0:
            out[j] = stats.spearmanr(x[keep], B[keep, j]).statistic
    return out


def corr_reference(x, B):
    """Pearson/Spearman of fixed x against each bootstrap column of B (nan-aware)."""
    x = np.asarray(x, float)
    return _masked_pearson(x, np.asarray(B, float)), _spearman_cols(x, np.asarray(B, float))


def observed_corr(x, y):
    keep = np.isfinite(x) & np.isfinite(y)
    x, y = np.asarray(x)[keep], np.asarray(y)[keep]
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan"), float("nan")
    return float(stats.pearsonr(x, y).statistic), float(stats.spearmanr(x, y).statistic)


def binomial_se(tpr, positives):
    """Plug-in binomial SE of a group TPR: sqrt(t(1-t)/P). NaN when P == 0."""
    tpr, positives = np.asarray(tpr, float), np.asarray(positives, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.sqrt(tpr * (1 - tpr) / positives)


def heterogeneous_se(fn_of_positives):
    """SE of a TPR given the observed positives, with case-specific hit probabilities 1-fn_i:
    sqrt(sum fn_i (1-fn_i)) / P (Poisson-binomial variance; conditional on labels, independent decisions)."""
    f = np.asarray(fn_of_positives, float)
    return float(np.sqrt((f * (1 - f)).sum()) / len(f)) if len(f) else float("nan")


def percentile_p(observed, ref):
    """Fraction of finite reference draws <= observed, and two-sided p = 2*min(F, 1-F+1/n) (clipped)."""
    ref = np.asarray(ref, float)
    ref = ref[np.isfinite(ref)]
    if not np.isfinite(observed) or len(ref) == 0:
        return float("nan"), float("nan")
    f = float((ref <= observed).mean())
    lo, hi = (ref <= observed).mean(), (ref >= observed).mean()
    return f, float(min(1.0, 2 * min(lo, hi)))
