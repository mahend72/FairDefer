"""Toy-array correctness tests only; these produce no experimental claims."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import fair_heuristic_baseline as fh  # noqa: E402


def toy(seed=0, n=120, j=4):
    r = np.random.default_rng(seed)
    p = r.uniform(.05, .6, n)
    fn = np.column_stack([np.zeros(n), r.uniform(0, .5, (n, j))])
    fp = np.column_stack([np.ones(n), r.uniform(0, .3, (n, j))])
    g = (r.random(n) < .4).astype(int)
    costs = p[:, None] * fn + (1 - p[:, None]) * .1 * fp
    h = np.array([20, 15, 25, 10][:j])
    return p, 1 - fn, costs, g, h


def test_min_cost_is_capacity_feasible_and_optimal_vs_pointwise_bound():
    p, t, costs, g, h = toy()
    a = fh.min_cost_assignment(costs, h)
    assert (np.bincount(a, minlength=len(h) + 1)[1:] <= h).all()
    assert costs[np.arange(len(a)), a].sum() >= costs.min(axis=1).sum() - 1e-9


def test_local_search_is_feasible_budgeted_and_never_worsens_gap():
    for s in range(5):
        p, t, costs, g, h = toy(s)
        a, info = fh.fair_swap(p, t, costs, g, h, eps=0.0, mu=5.0, cost_budget=0.05)
        assert (np.bincount(a, minlength=len(h) + 1)[1:] <= h).all()
        assert info["cost_increase_frac"] <= 0.05 + 1e-9
        assert info["eo_gap"] <= info["start_eo_gap"] + 1e-12
        assert abs(info["eo_gap"] - fh.eo_gap(p, t, a, g)) < 1e-12


def test_zero_budget_and_zero_penalty_recover_min_cost_cost():
    p, t, costs, g, h = toy(7)
    a, info = fh.fair_swap(p, t, costs, g, h, mu=0.0, cost_budget=0.0)
    assert abs(info["cost"] - info["base_cost"]) < 1e-9


def test_deterministic():
    p, t, costs, g, h = toy(3)
    a1, _ = fh.fair_swap(p, t, costs, g, h, mu=2.0)
    a2, _ = fh.fair_swap(p, t, costs, g, h, mu=2.0)
    assert (a1 == a2).all()
