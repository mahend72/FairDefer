"""Baseline assignments use the same estimated costs and human budgets."""
import numpy as np
from .routing import validate_assignment


def pointwise(costs, capacities, method="OvA", seed=0):
    n, w = costs.shape
    if method in ("OC", "FR"):
        return np.zeros(n, dtype=int)
    if method not in ("OvA", "Random"):
        raise ValueError(method)
    remaining = np.asarray(capacities).copy()
    rng = np.random.default_rng(seed)
    a = np.zeros(n, dtype=int)
    for j in range(n):
        available = np.r_[0, np.flatnonzero(remaining > 0) + 1]
        if method == "Random":
            i = rng.choice(available)
        else:
            i = available[np.argmin(costs[j, available])]
        a[j] = i
        if i:
            remaining[i - 1] -= 1
    validate_assignment(a, capacities, n)
    return a
