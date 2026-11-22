"""FairSwap: an INDEPENDENTLY IMPLEMENTED fairness-aware allocation heuristic (not a published method, not FairDefer).

No published method was verified as applicable to this frozen setting (see experiment_report.md); this is a clearly labelled heuristic.
Pipeline (no CP-SAT, no joint fairness-constrained optimisation):
  1. min-cost capacity-feasible assignment on estimated decision costs (Hungarian algorithm over expanded capacity slots);
  2. capacity-preserving local search (single moves into free capacity and pairwise worker swaps) that lowers
        penalised objective = total expected cost + mu * max(0, EO_gap - eps) * N   (EO_gap = expected-TPR gap, FairDefer's F0 definition),
     subject to a hard cap on the cost increase over step 1 (cost_budget, a fraction).
Hyper-parameters (mu, cost_budget, eps) MUST be chosen on the validation split only; this module never sees labels.
"""
import numpy as np
from scipy.optimize import linear_sum_assignment


def min_cost_assignment(costs, h):
    """Column 0 is the unconstrained machine; human worker j has capacity h[j-1]."""
    n, w = costs.shape
    cols, owner = [np.zeros(n, int)], [0]
    slot_cost = [costs[:, [0]].repeat(n, axis=1)]
    for j in range(1, w):
        k = int(min(h[j - 1], n))
        if k:
            slot_cost.append(costs[:, [j]].repeat(k, axis=1))
            owner += [j] * k
    owner = np.concatenate([np.zeros(n, int), np.array(owner[1:], int)]) if len(owner) > 1 else np.zeros(n, int)
    M = np.hstack(slot_cost)
    r, c = linear_sum_assignment(M)
    a = np.empty(n, int)
    a[r] = owner[c]
    return a


def eo_gap(p, t, a, groups, delta=1.0, min_mass=5.0):
    tprs = []
    for g in np.unique(groups):
        m = groups == g
        mass = p[m].sum()
        if mass >= min_mass:
            tprs.append((p[m] * t[np.flatnonzero(m), a[m]]).sum() / max(mass, delta))
    return (max(tprs) - min(tprs)) if len(tprs) >= 2 else 0.0


def fair_swap(p, t, costs, groups, h, eps=0.0, mu=1.0, cost_budget=0.05, delta=1.0, min_mass=5.0, max_sweeps=20):
    """Return (assignment, info). t = 1 - fn (per-worker TP probability), costs = expected decision cost matrix."""
    p, t, costs, groups = map(np.asarray, (p, t, costs, groups))
    n, w = costs.shape
    h = np.asarray(h)
    a = min_cost_assignment(costs, h)
    base_cost = float(costs[np.arange(n), a].sum())
    cap_cost = base_cost + abs(base_cost) * cost_budget + 1e-12
    load = np.bincount(a, minlength=w)

    def pen(cur_cost, cur_gap):
        return cur_cost + mu * max(0.0, cur_gap - eps) * n

    cost, gap = base_cost, eo_gap(p, t, a, groups, delta, min_mass)
    start_gap, best = gap, pen(base_cost, gap)
    for _ in range(max_sweeps):
        improved = False
        for i in range(n):
            for j in range(w):                         # single move into free capacity
                if j == a[i] or (j > 0 and load[j] >= h[j - 1]):
                    continue
                c2 = cost + costs[i, j] - costs[i, a[i]]
                if c2 > cap_cost:
                    continue
                old = a[i]; a[i] = j
                g2 = eo_gap(p, t, a, groups, delta, min_mass)
                if pen(c2, g2) < best - 1e-12:
                    load[old] -= 1; load[j] += 1; cost, gap, best, improved = c2, g2, pen(c2, g2), True
                else:
                    a[i] = old
        idx = np.flatnonzero(a > 0)                    # pairwise swaps between deferred cases (capacity-neutral)
        for x in range(len(idx)):
            for y in range(x + 1, len(idx)):
                i, k = idx[x], idx[y]
                if a[i] == a[k] or groups[i] == groups[k]:
                    continue
                c2 = cost + costs[i, a[k]] + costs[k, a[i]] - costs[i, a[i]] - costs[k, a[k]]
                if c2 > cap_cost:
                    continue
                a[i], a[k] = a[k], a[i]
                g2 = eo_gap(p, t, a, groups, delta, min_mass)
                if pen(c2, g2) < best - 1e-12:
                    cost, gap, best, improved = c2, g2, pen(c2, g2), True
                else:
                    a[i], a[k] = a[k], a[i]
        if not improved:
            break
    info = {"base_cost": base_cost, "cost": cost, "start_eo_gap": start_gap, "eo_gap": gap,
            "cost_increase_frac": (cost - base_cost) / max(abs(base_cost), 1e-12)}
    return a, info
