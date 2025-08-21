"""Integer CP-SAT assignment. This module never receives labels or expert decisions."""
from dataclasses import asdict, dataclass
from itertools import combinations
from math import ceil, floor, gcd
import time

import numpy as np
from ortools.sat.python import cp_model


@dataclass
class Fairness:
    eo: float | None = None
    deferral: float | None = None
    concentration: float | None = None
    cost: float | None = None
    cost_reference: float = 1.0
    delta: float = 1.0
    min_mass: float = 5.0
    soft: bool = False
    rho_eo: float = 100.0
    rho_def: float = 100.0
    rho_cost: float = 100.0


class NoFeasibleAssignment(RuntimeError):
    def __init__(self, metadata):
        self.metadata = metadata
        super().__init__(f"No feasible CP-SAT assignment: {metadata}")


def expected_cost(p, fn, fp, lam):
    p, fn, fp = map(np.asarray, (p, fn, fp))
    if fn.shape != fp.shape or fn.ndim != 2 or fn.shape[0] != len(p):
        raise ValueError("Expected N x (J+1) worker probabilities")
    if lam < 0 or any(not np.isfinite(x).all() or (x < 0).any() or (x > 1).any() for x in (p, fn, fp)):
        raise ValueError("Probabilities must be finite in [0,1]; lambda >= 0")
    return p[:, None] * fn + (1 - p[:, None]) * lam * fp


def scale_round(x, scale):
    if scale < 1 or int(scale) != scale:
        raise ValueError("Positive integer scale required")
    return np.rint(np.asarray(x) * scale).astype(np.int64)


def validate_assignment(assignment, h, n):
    a = np.asarray(assignment)
    if a.shape != (n,) or not np.issubdtype(a.dtype, np.integer):
        raise AssertionError("One integer worker per case required")
    if (a < 0).any() or (a > len(h)).any():
        raise AssertionError("Invalid worker")
    if (np.bincount(a, minlength=len(h) + 1)[1:] > h).any():
        raise AssertionError("Human capacity exceeded")


def expected_tpr(p, t, assignment, groups, delta=1, min_mass=5):
    result = {}
    for g in np.unique(groups):
        mask = groups == g
        mass = float(p[mask].sum())
        tp = float((p[mask] * t[np.flatnonzero(mask), assignment[mask]]).sum())
        result[int(g)] = {"positive_mass": mass, "tp": tp,
                          "tpr": tp / max(mass, delta), "eligible": mass >= min_mass}
    return result


def constraint_audit(p, t, costs, assignment, groups, fair):
    n = len(p)
    selected = costs[np.arange(n), assignment]
    deferred = assignment > 0
    tp = expected_tpr(p, t, assignment, groups, fair.delta, fair.min_mass)
    eligible = [g for g, v in tp.items() if v["eligible"]]
    violations = {}
    if fair.eo is not None:
        for g, k in combinations(eligible, 2):
            violations[f"eo:{g}:{k}"] = max(0.0, abs(tp[g]["tpr"] - tp[k]["tpr"]) - fair.eo)
    for g in np.unique(groups):
        mask = groups == g
        if fair.deferral is not None:
            violations[f"def:{g}"] = max(0.0, abs(deferred[mask].mean() - deferred.mean()) - fair.deferral)
        if fair.cost is not None:
            violations[f"cost:{g}"] = max(0.0, abs(selected[mask].mean() - selected.mean()) - fair.cost * fair.cost_reference)
        if fair.concentration is not None:
            counts = np.bincount(assignment[mask], minlength=costs.shape[1])[1:]
            violations[f"conc:{g}"] = max(0.0, counts.max(initial=0) / mask.sum() - fair.concentration)
    return violations


def solve(p, fn, fp, groups, capacities, lam, fairness=None, scale=10000,
          time_limit=300, workers=1, seed=0, hint=None):
    started = time.perf_counter()
    fair = fairness or Fairness()
    if fair.delta <= 0 or fair.min_mass < 0 or fair.cost_reference <= 0:
        raise ValueError("Invalid fairness stabilisers/reference")
    for value in (fair.eo, fair.deferral, fair.cost, fair.concentration):
        if value is not None and not 0 <= value <= 1:
            raise ValueError("Fairness tolerances must be in [0,1]")
    if min(fair.rho_eo, fair.rho_def, fair.rho_cost) < 0:
        raise ValueError("Negative slack penalty")
    p, fn, fp, groups, h = map(np.asarray, (p, fn, fp, groups, capacities))
    costs = expected_cost(p, fn, fp, lam)
    n, w = costs.shape
    if n == 0 or len(groups) != n or len(h) != w - 1 or (h < 0).any() or not np.equal(h, np.floor(h)).all():
        raise ValueError("Invalid batch/groups/capacities")
    c = scale_round(costs, scale)
    tp = scale_round(p[:, None] * (1 - fn), scale)
    model = cp_model.CpModel()
    a = [[model.new_bool_var(f"a_{j}_{i}") for i in range(w)] for j in range(n)]
    for row in a:
        model.add_exactly_one(row)
    for i in range(1, w):
        model.add(sum(a[j][i] for j in range(n)) <= int(h[i - 1]))
    group_ids = {int(g): np.flatnonzero(groups == g).tolist() for g in np.unique(groups)}
    cost_expr = sum(int(c[j, i]) * a[j][i] for j in range(n) for i in range(w))
    total_def = sum(1 - a[j][0] for j in range(n))
    penalties, slacks, rounding = [], {}, {}

    def bound_abs(expr, denominator, tolerance, name, rho, max_rate=1.0):
        """expr/denominator is in natural rate/cost units; slack on ~1/S grid.

        Cross products stay integer. Reducing EO denominators by their gcd avoids
        unnecessary large coefficients. Penalties are rounded in objective units.
        """
        denominator = int(denominator)
        rhs = floor(float(tolerance) * denominator + 1e-9)
        slack_expr = 0
        if fair.soft:
            unit = max(1, ceil(denominator / scale))
            upper = ceil(max_rate * denominator / unit) + 1
            slack = model.new_int_var(0, upper, "s_" + name)
            slack_expr = unit * slack
            weight = max(1, round(rho * scale * unit / denominator)) if rho else 0
            penalties.append(weight * slack)
            slacks[name] = (slack, unit / denominator)
            rounding[name] = {"slack_step": unit / denominator,
                              "effective_penalty": weight * denominator / (scale * unit)}
        model.add(expr <= rhs + slack_expr)
        model.add(-expr <= rhs + slack_expr)

    mass = {g: float(p[idx].sum()) for g, idx in group_ids.items()}
    den = {g: max(1, int(round(max(v, fair.delta) * scale))) for g, v in mass.items()}
    if fair.eo is not None:
        eligible = [g for g in group_ids if mass[g] >= fair.min_mass]
        for g, k in combinations(eligible, 2):
            common = gcd(den[g], den[k])
            dg, dk = den[g] // common, den[k] // common
            tg = sum(int(tp[j, i]) * a[j][i] for j in group_ids[g] for i in range(w))
            tk = sum(int(tp[j, i]) * a[j][i] for j in group_ids[k] for i in range(w))
            bound_abs(dk * tg - dg * tk, den[g] * dk, fair.eo,
                      f"eo:{g}:{k}", fair.rho_eo, 2.0)
    for g, idx in group_ids.items():
        ng = len(idx)
        if fair.deferral is not None:
            gd = sum(1 - a[j][0] for j in idx)
            bound_abs(n * gd - ng * total_def, n * ng, fair.deferral, f"def:{g}", fair.rho_def)
        if fair.concentration is not None:
            for i in range(1, w):
                model.add(sum(a[j][i] for j in idx) <= floor(fair.concentration * ng + 1e-9))
        if fair.cost is not None:
            gc = sum(int(c[j, i]) * a[j][i] for j in idx for i in range(w))
            bound_abs(n * gc - ng * cost_expr, scale * n * ng,
                      fair.cost * fair.cost_reference, f"cost:{g}", fair.rho_cost, max(1.0, lam))
    model.minimize(cost_expr + sum(penalties))
    if hint is not None:
        validate_assignment(hint, h, n)
        for j in range(n):
            for i in range(w):
                model.add_hint(a[j][i], int(hint[j] == i))
    invalid = model.validate()
    if invalid:
        raise ValueError(f"Invalid CP-SAT model (check integer overflow): {invalid}")
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    solver.parameters.num_search_workers = workers
    solver.parameters.random_seed = int(seed)
    status = solver.solve(model)
    metadata = {"solver_status": solver.status_name(status), "solver_runtime": solver.wall_time,
                "total_runtime": time.perf_counter() - started,
                "optimal": status == cp_model.OPTIMAL, "feasible": status in (cp_model.FEASIBLE, cp_model.OPTIMAL),
                "scale": scale, "fairness": asdict(fair), "slack_grid": rounding}
    if not metadata["feasible"]:
        raise NoFeasibleAssignment(metadata)
    assignment = np.array([next(i for i in range(w) if solver.value(a[j][i])) for j in range(n)])
    validate_assignment(assignment, h, n)
    slack_values = {name: solver.value(v) * unit for name, (v, unit) in slacks.items()}
    violations = constraint_audit(p, 1 - fn, costs, assignment, groups, fair)
    metadata.update(objective=solver.objective_value / scale,
                    best_bound=solver.best_objective_bound / scale,
                    optimality_gap=max(0.0, (solver.objective_value - solver.best_objective_bound) / max(abs(solver.objective_value), 1e-12)),
                    expected_assignment_cost=float(costs[np.arange(n), assignment].sum()),
                    slack_values=slack_values, actual_violations=violations,
                    fairness_satisfied_without_slack=all(v == 0 for v in slack_values.values()) and all(v <= 1e-12 for v in violations.values()))
    # A continuous/raw violation can arise from integer rounding even with zero slack.
    # Record an explicit conservative bound; never label that as exact satisfaction.
    metadata["cost_rounding_error_bound"] = n / (2 * scale)
    metadata["eo_rounding_error_bound"] = sum((len(group_ids[g]) + 1) / (2 * den[g]) for g in group_ids)
    return assignment, metadata
