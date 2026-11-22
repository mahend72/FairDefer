import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from eo_bootstrap_core import (binomial_se, corr_reference, eligible_groups, gaps_from_counts,
                               heterogeneous_se, observed_corr, percentile_p, simulate_counts)

R = 4000


def run(p, fn, groups, labels, mode, seed=1, reps=R):
    rng = np.random.default_rng(seed)
    ids, P, TP = simulate_counts(p, fn, groups, labels, rng, reps, mode)
    return ids, P, TP


def test_full_mode_marginals_match_analytic():
    n = 400
    p, fn, g = np.full(n, .3), np.full(n, .2), np.zeros(n, int)
    _, P, TP = run(p, fn, g, None, "full")
    assert abs(P.mean() - n * .3) < 1.0                    # E[P] = sum p
    assert abs(TP.mean() - n * .3 * .8) < 1.0               # E[TP] = sum p(1-fn)
    assert abs(P.var() - n * .3 * .7) < 0.1 * n * .21       # Binomial variance
    # decision/label coupling: TP <= P always
    assert (TP <= P).all()


def test_decision_only_variance_is_binomial_given_positives():
    n_pos = 100
    y = np.r_[np.ones(n_pos), np.zeros(50)].astype(int)
    p, fn, g = np.full(150, .5), np.full(150, .1), np.zeros(150, int)
    _, P, TP = run(p, fn, g, y, "decision_only")
    assert (P == n_pos).all()
    tpr = TP[0] / P[0]
    assert abs(tpr.mean() - .9) < 3e-3
    assert abs(tpr.var() - .9 * .1 / n_pos) < 0.1 * .9 * .1 / n_pos
    assert abs(np.sqrt(tpr.var()) - binomial_se(.9, n_pos)) < 3e-3


def test_heterogeneous_se_is_below_binomial_at_same_mean():
    fn = np.r_[np.zeros(50), np.full(50, .4)]               # mean fn .2, heterogeneous
    assert heterogeneous_se(fn) < binomial_se(.8, 100)


def test_deterministic_workers_give_zero_sampling_variance():
    n = 200
    g = np.r_[np.zeros(100), np.ones(100)].astype(int)
    _, P, TP = run(np.full(n, .5), np.zeros(n), g, None, "full")   # fn=0: every positive caught
    absgap, signed, undefined = gaps_from_counts(P, TP, np.array([True, True]))
    assert (TP == P).all() and np.nanmax(absgap) == 0 and np.nanmax(np.abs(signed)) == 0


def test_perfect_eo_in_expectation_has_positive_realised_gap_and_zero_mean_signed_diff():
    n = 300
    g = np.r_[np.zeros(n), np.ones(n)].astype(int)
    p, fn = np.full(2 * n, .2), np.full(2 * n, .15)       # identical surrogate TPR in both groups
    _, P, TP = run(p, fn, g, None, "full")
    absgap, signed, _ = gaps_from_counts(P, TP, np.array([True, True]))
    assert abs(np.nanmean(signed)) < 4 * np.nanstd(signed) / np.sqrt(R)
    assert np.nanmean(absgap) > 0.01                       # noise alone creates realised gap
    # folded-normal: E|X| = sd*sqrt(2/pi)
    assert abs(np.nanmean(absgap) - np.nanstd(signed) * np.sqrt(2 / np.pi)) < 0.002


def test_asymmetric_group_sizes_dominated_by_small_group():
    g = np.r_[np.zeros(20), np.ones(2000)].astype(int)
    p, fn = np.full(2020, .5), np.full(2020, .2)
    _, P, TP = run(p, fn, g, None, "full", reps=R)
    with np.errstate(invalid="ignore"):
        t0, t1 = TP[0] / P[0], TP[1] / P[1]
    assert np.nanstd(t0) > 5 * np.nanstd(t1)
    se_pred = np.sqrt(.8 * .2 / 10)                         # small group: ~10 positives
    assert abs(np.nanstd(t0) - se_pred) < 0.1 * se_pred


def test_zero_positive_group_is_flagged_undefined_not_zero():
    g = np.r_[np.zeros(30), np.ones(30)].astype(int)
    y = np.r_[np.zeros(30), np.ones(30)].astype(int)       # group 0 has no actual positives
    _, P, TP = run(np.full(60, .5), np.full(60, .1), g, y, "decision_only", reps=50)
    absgap, signed, undefined = gaps_from_counts(P, TP, np.array([True, True]))
    assert undefined.all() and np.isnan(absgap).all() and np.isnan(signed).all()


def test_fewer_than_two_eligible_groups_is_undefined():
    absgap, _, _ = gaps_from_counts(np.ones((2, 3)), np.ones((2, 3)), np.array([True, False]))
    assert np.isnan(absgap).all()


def test_eligibility_uses_expected_mass_threshold_five():
    p = np.r_[np.full(10, .5), np.full(10, .49)]
    g = np.r_[np.zeros(10), np.ones(10)].astype(int)
    _, mass, el = eligible_groups(p, g, 5.0)
    assert el.tolist() == [True, False] and mass[0] == pytest.approx(5.0)


def test_same_seed_reproduces_and_different_seed_differs():
    args = (np.full(50, .4), np.full(50, .2), np.zeros(50, int), None, "full")
    a, b = run(*args, seed=7, reps=20)[1], run(*args, seed=7, reps=20)[1]
    c = run(*args, seed=8, reps=20)[1]
    assert (a == b).all() and not (a == c).all()


def test_corr_reference_matches_scipy_and_handles_nan():
    rng = np.random.default_rng(0)
    x = rng.normal(size=60)
    B = rng.normal(size=(60, 5)) + x[:, None]
    B[3, 1] = np.nan
    pear, spear = corr_reference(x, B)
    keep = np.isfinite(B[:, 1])
    ref = observed_corr(x[keep], B[keep, 1])
    assert pear[1] == pytest.approx(ref[0]) and spear[1] == pytest.approx(ref[1])
    assert pear[0] == pytest.approx(observed_corr(x, B[:, 0])[0])


def test_percentile_p_bounds():
    f, p = percentile_p(0.0, np.arange(1, 101))
    assert f == 0 and p == 0
    f, p = percentile_p(50.5, np.arange(1, 101))
    assert p == pytest.approx(1.0)
    assert np.isnan(percentile_p(np.nan, [1, 2])[0])
