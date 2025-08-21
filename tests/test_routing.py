from itertools import product

import numpy as np
import pytest

from fairdefer.baselines import pointwise
from fairdefer.routing import (Fairness, NoFeasibleAssignment, constraint_audit,
    expected_cost, expected_tpr, scale_round, solve, validate_assignment)


def test_cost_formula():
    p = np.array([0.2, 0.8])
    fn = np.array([[0.1, 0.3], [0.4, 0.5]])
    fp = np.array([[0.2, 0.8], [0.6, 0.1]])
    np.testing.assert_allclose(expected_cost(p, fn, fp, 0.25), [[0.06, 0.22], [0.35, 0.405]])


def test_integer_error_and_order():
    x = np.random.default_rng(8).uniform(size=10000)
    q = scale_round(x, 10000)
    assert np.max(abs(q/10000-x)) <= 0.5/10000 + 1e-15
    assert np.all(np.diff(q[np.argsort(x)]) >= 0)
    # Strict order is only guaranteed for separation > 1/S; ties are possible.
    assert scale_round([0.00001, 0.00002], 10000).tolist() == [0, 0]


def test_expected_tpr_floor_and_eligibility():
    p = np.array([0.2, 0.3, 0.9])
    t = np.array([[0.1, 0.8], [0.2, 0.6], [0.4, 1.0]])
    result = expected_tpr(p, t, np.array([1, 1, 0]), np.array([0, 0, 1]), delta=1, min_mass=0.7)
    assert result[0]["tpr"] == pytest.approx(0.34)
    assert result[1]["tpr"] == pytest.approx(0.36)
    assert not result[0]["eligible"] and result[1]["eligible"]


def test_known_global_optimum_beats_greedy():
    # Human's benefit on case 2 is larger, so reserve their single slot.
    p = np.ones(2)
    fn = np.array([[0.2, 0.1], [0.9, 0.0]])
    fp = np.zeros_like(fn)
    a, meta = solve(p, fn, fp, np.array([0, 1]), np.array([1]), 0.1)
    assert a.tolist() == [0, 1]
    assert meta["optimal"] and meta["expected_assignment_cost"] == pytest.approx(0.2)
    assert pointwise(fn, np.array([1])).tolist() == [1, 0]


@pytest.mark.parametrize("method", ["Random", "OvA", "OC", "FR"])
def test_baseline_capacities(method):
    c = np.random.default_rng(5).uniform(size=(50, 4))
    h = np.array([2, 0, 4])
    a = pointwise(c, h, method, 71)
    validate_assignment(a, h, 50)
    np.testing.assert_array_equal(a, pointwise(c, h, method, 71))


def test_deferral_parity_changes_assignment():
    p = np.ones(4)
    fn = np.array([[1, 0], [1, 0], [0, 1], [0, 1]])
    a, _ = solve(p, fn, np.zeros_like(fn), np.array([0, 0, 1, 1]), np.array([2]), 0.1,
                 Fairness(deferral=0))
    assert (a[:2] > 0).sum() == (a[2:] > 0).sum()


def test_concentration_hard_even_with_slack():
    p = np.ones(4)
    fn = np.tile([1.0, 0.0], (4, 1))
    a, _ = solve(p, fn, np.zeros_like(fn), np.zeros(4, int), np.array([4]), 0.1,
                 Fairness(concentration=0.5, soft=True))
    assert (a == 1).sum() == 2


def test_eo_constraint():
    p = np.ones(4)
    fn = np.array([[0.0, 1.0], [0.0, 1.0], [1.0, 0.0], [1.0, 0.0]])
    g = np.array([0, 0, 1, 1])
    a, m = solve(p, fn, np.zeros_like(fn), g, np.array([2]), 0.1,
                 Fairness(eo=0, min_mass=1))
    t = expected_tpr(p, 1-fn, a, g, min_mass=1)
    assert t[0]["tpr"] == pytest.approx(t[1]["tpr"])
    assert m["fairness_satisfied_without_slack"]


def test_cost_parity():
    p = np.ones(4)
    fn = np.array([[0.1, 0.5], [0.1, 0.5], [0.5, 0.1], [0.5, 0.1]])
    g = np.array([0, 0, 1, 1])
    a, _ = solve(p, fn, np.zeros_like(fn), g, np.array([2]), 0.1, Fairness(cost=0))
    chosen = fn[np.arange(4), a]
    assert chosen[:2].mean() == pytest.approx(chosen[2:].mean())


@pytest.mark.parametrize("kind", ["eo", "cost"])
def test_infeasible_strict_and_positive_soft_slack(kind):
    p = np.ones(2)
    fn = np.array([[0.0], [1.0]])
    fair = Fairness(**{kind: 0}, min_mass=0)
    with pytest.raises(NoFeasibleAssignment):
        solve(p, fn, np.zeros_like(fn), np.array([0, 1]), np.array([], int), 0.1, fair)
    fair.soft = True
    _, meta = solve(p, fn, np.zeros_like(fn), np.array([0, 1]), np.array([], int), 0.1, fair)
    assert sum(meta["slack_values"].values()) == pytest.approx(1.0)
    assert not meta["fairness_satisfied_without_slack"]


def test_soft_deferral_uses_positive_slack_when_worth_cost():
    fn = np.array([[1.0, 0.0], [0.0, 1.0]])
    _, m = solve(np.ones(2), fn, np.zeros_like(fn), np.array([0, 1]), np.array([1]), 0.1,
                 Fairness(deferral=0, soft=True, rho_def=0.001))
    assert sum(m["slack_values"].values()) > 0


def test_bruteforce_all_constraints_matches_integer_optimum():
    rng = np.random.default_rng(61)
    n, w = 5, 3
    p = np.array([0.5]*n)
    fn = rng.integers(0, 10, size=(n,w)) / 10
    fp = rng.integers(0, 10, size=(n,w)) / 10
    g, h = np.array([0,0,1,1,1]), np.array([2,2])
    fair = Fairness(eo=0.4, deferral=0.4, cost=0.4, concentration=0.7, min_mass=0)
    costs = expected_cost(p, fn, fp, 0.2)
    candidates = []
    for tup in product(range(w), repeat=n):
        a = np.array(tup)
        try:
            validate_assignment(a, h, n)
        except AssertionError:
            continue
        if max(constraint_audit(p, 1-fn, costs, a, g, fair).values(), default=0) < 1e-12:
            candidates.append(costs[np.arange(n), a].sum())
    a, m = solve(p, fn, fp, g, h, 0.2, fair)
    assert m["optimal"]
    assert costs[np.arange(n), a].sum() == pytest.approx(min(candidates))


def test_no_eligible_eo_pairs_and_zero_capacity():
    a, meta = solve(np.array([0.1,0.1]), np.ones((2,2)), np.zeros((2,2)),
                    np.array([0,1]), np.array([0]), 0.1, Fairness(eo=0))
    assert a.tolist() == [0,0]
    assert meta["slack_values"] == {}


def test_fixed_seed_assignment_determinism():
    rng = np.random.default_rng(13)
    args = (rng.random(20), rng.random((20,4)), rng.random((20,4)), np.arange(20)%2,
            np.array([4,4,4]), 0.057, Fairness(eo=0.05, min_mass=1, soft=True))
    a, _ = solve(*args, seed=4)
    b, _ = solve(*args, seed=4)
    np.testing.assert_array_equal(a,b)
