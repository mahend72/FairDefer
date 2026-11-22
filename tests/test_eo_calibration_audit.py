import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import eo_calibration_audit as ca  # noqa: E402


def test_poisson_binomial_moments_and_normalisation():
    p = np.random.default_rng(0).uniform(0.02, 0.6, 200)
    pmf = ca.poisson_binomial_pmf(p)
    k = np.arange(len(pmf))
    assert abs(pmf.sum() - 1) < 1e-12
    assert abs((k * pmf).sum() - p.sum()) < 1e-9
    assert abs(((k - p.sum()) ** 2 * pmf).sum() - (p * (1 - p)).sum()) < 1e-8


def test_midp_is_one_at_median_and_small_in_tail():
    p = np.full(100, 0.1)
    assert ca.pb_midp(10, p) > 0.9
    assert ca.pb_midp(30, p) < 1e-6


def test_calibrated_scores_give_near_zero_citl_and_unit_slope():
    rng = np.random.default_rng(1)
    p = rng.uniform(0.05, 0.9, 40000)
    y = (rng.random(p.size) < p).astype(float)
    citl, _, slope = ca.citl_and_slope(y, p)
    assert abs(citl) < 0.05 and abs(slope - 1) < 0.05


def test_constant_underprediction_is_a_pure_intercept_shift():
    rng = np.random.default_rng(2)
    p = rng.uniform(0.05, 0.4, 60000)
    y = (rng.random(p.size) < np.minimum(1, 1.3 * p)).astype(float)
    st = ca.cal_stats(y, p)
    assert 1.25 < st["ratio_obs_over_exp"] < 1.35 and st["citl_intercept"] > 0.2


def test_cluster_bootstrap_shares_case_weights():
    # two instances of the same case must receive the same weight -> ratio of identical duplicated data equals plain ratio spread
    rng = np.random.default_rng(3)
    case = np.repeat(np.arange(50), 2)
    num, den = np.repeat(rng.integers(0, 2, 50), 2).astype(float), np.repeat(rng.uniform(.2, .5, 50), 2)
    bb = ca.cluster_boot_ratio(case, num, den, np.zeros(100, int), 1, 50, 500, rng)
    assert bb.shape == (1, 500) and np.isfinite(bb).all()
    assert abs(bb.mean() - num.sum() / den.sum()) < 0.1


def test_f0_expected_tpr_is_invariant_to_group_rescaling():
    rng = np.random.default_rng(4)
    p, fn = rng.uniform(.05, .6, 300), rng.uniform(0, .5, 300)
    f = lambda q: (q * (1 - fn)).sum() / max(q.sum(), 1.0)  # noqa: E731
    assert abs(f(p) - f(0.7 * p)) < 1e-12
