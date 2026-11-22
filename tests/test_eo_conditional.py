import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from eo_bootstrap_core import gaps_from_counts
from eo_conditional_core import conditional_counts, uniform


def test_uniform_is_deterministic_and_uniform():
    a = uniform(7, 0, np.arange(2000), np.zeros(2000, int), 50)
    assert (a == uniform(7, 0, np.arange(2000), np.zeros(2000, int), 50)).all()
    assert 0 <= a.min() and a.max() < 1
    assert abs(a.mean() - .5) < .005
    assert stats.kstest(a.ravel(), "uniform").pvalue > 1e-3


def test_uniform_independent_across_cases_reps_and_streams():
    a = uniform(7, 0, np.arange(3000), np.zeros(3000, int), 4)
    assert abs(np.corrcoef(a[:, 0], a[:, 1])[0, 1]) < .05            # across replicates
    assert abs(np.corrcoef(a[:-1, 0], a[1:, 0])[0, 1]) < .05         # across adjacent cases
    b = uniform(7, 1, np.arange(3000), np.zeros(3000, int), 4)
    assert abs(np.corrcoef(a[:, 0], b[:, 0])[0, 1]) < .05            # different stream
    c = uniform(7, 0, np.arange(3000), np.ones(3000, int), 4)
    assert abs(np.corrcoef(a[:, 0], c[:, 0])[0, 1]) < .05            # different worker, same case


def test_same_case_same_worker_shares_outcome_across_policies():
    # two "policies" see the same cases in a different order / subset; shared case-worker pairs must agree
    ids = np.arange(100)
    u1 = uniform(3, 0, ids, np.full(100, 5), 20)
    perm = np.random.default_rng(0).permutation(100)
    u2 = uniform(3, 0, ids[perm], np.full(100, 5), 20)
    assert (u1[perm] == u2).all()
    u3 = uniform(3, 0, ids, np.full(100, 6), 20)
    assert not (u1 == u3).any()


def test_conditional_counts_fix_positives_and_match_binomial_moments():
    n = 400
    labels = np.r_[np.ones(300), np.zeros(100)].astype(int)
    groups = np.r_[np.zeros(150), np.ones(250)].astype(int)
    fn = np.full(n, .2)
    ids, P, TP = conditional_counts(fn, labels, groups, np.arange(n), np.ones(n, int), 1, 0, 3000)
    assert (P == P[:, :1]).all() and P[:, 0].sum() == 300           # labels fixed
    p0 = P[0, 0]
    tpr = TP[0] / p0
    assert abs(tpr.mean() - .8) < .004
    assert abs(tpr.var() - .8 * .2 / p0) < .1 * .8 * .2 / p0


def test_deterministic_worker_has_no_variance_and_zero_positive_group_undefined():
    n = 100
    labels = np.r_[np.zeros(50), np.ones(50)].astype(int)           # group 0 has no positives
    groups = np.r_[np.zeros(50), np.ones(50)].astype(int)
    _, P, TP = conditional_counts(np.zeros(n), labels, groups, np.arange(n), np.zeros(n, int), 1, 0, 30)
    assert (TP[1] == P[1]).all()                                    # fn=0 -> always caught
    absgap, signed, undefined = gaps_from_counts(P, TP, np.array([True, True]))
    assert undefined.all() and np.isnan(absgap).all()


def test_pairing_makes_policy_difference_less_variable_than_independent_streams():
    n = 600
    rng = np.random.default_rng(0)
    labels = np.ones(n, int)
    groups = (np.arange(n) % 2).astype(int)
    case = np.arange(n)
    fn = np.full(n, .3)
    w = np.ones(n, int)
    sd = {}
    for name, (s1, s2) in {"paired": (0, 0), "independent": (0, 1)}.items():
        _, P, A = conditional_counts(fn, labels, groups, case, w, 11, s1, 1500)
        _, _, B = conditional_counts(fn, labels, groups, case, w, 11, s2, 1500)
        sd[name] = np.std(A[0] / P[0] - B[0] / P[0])
    assert sd["paired"] < 1e-12 < sd["independent"]                 # identical policies -> identical outcomes
