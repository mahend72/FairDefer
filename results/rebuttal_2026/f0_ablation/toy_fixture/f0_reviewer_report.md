# F0 ablation reviewer report (TOY FIXTURE)

**Status: TOY FIXTURE - not scientific evidence**

> **TOY FIXTURE. Synthetic data; these numbers are not manuscript evidence.**

## Realised EO gap, deferral gap, cost per 100 alerts (complete cases; mean ± 95% t half-width)

| ar | lambda | policy | complete/planned | EO gap | deferral gap | cost/100 | OPT/FEAS/UNK/INF batches |
|---|---|---|---|---|---|---|---|
| 0.15 | 0.285 | A | 3/3 | 0.0278 ± 0.0821 | 0.3024 | 5.553 ± 5.459 | 6/0/0/0 |
| 0.15 | 0.285 | B | 3/3 | 0.0455 ± 0.1193 | 0.3024 | 4.878 ± 4.070 | 6/0/0/0 |
| 0.15 | 0.285 | C | 3/3 | 0.0374 ± 0.0685 | 0.0266 | 6.128 ± 5.038 | 6/0/0/0 |
| 0.15 | 0.285 | D | 3/3 | 0.0374 ± 0.0685 | 0.0266 | 6.128 ± 5.038 | 6/0/0/0 |
| 0.15 | 0.285 | E | 3/3 | 0.0241 ± 0.0261 | 0.0292 | 6.068 ± 1.706 | 6/0/0/0 |
| 0.15 | 0.285 | F | 3/3 | 0.0241 ± 0.0261 | 0.0292 | 6.068 ± 1.706 | 6/0/0/0 |

## Primary comparison: E_Full - D_F1+F2 (F0 increment given F1+F2)

| ar | lambda | metric | pairs | diff | 95% CI | excludes 0 |
|---|---|---|---|---|---|---|
| 0.15 | 0.285 | delta_eo | 3/3 | -0.0133 | [-0.0609, 0.0344] | False |
| 0.15 | 0.285 | realised_eo | 3/3 | -0.0133 | [-0.0609, 0.0344] | False |
| 0.15 | 0.285 | delta_def | 3/3 | 0.0026 | [-0.0087, 0.0139] | False |
| 0.15 | 0.285 | cost_per100 | 3/3 | -0.0597 | [-3.5455, 3.4261] | False |

## Mechanical evidence for the five questions

1. F0 increment on realised EO gap (E-D): negative with CI excluding 0 in 0/1 regimes; positive with CI excluding 0 in 0.
2. See `f0_paired_comparisons.csv` rows `vs DeCCaF`: compare C (F1 only) with A and with E.
3. Cost increment (E-D) positive with CI excluding 0 in 0/1 regimes.
4. F2 redundancy and assignment changes: see `f0_constraint_activity.csv` (`f2_batches_structurally_redundant`, `frac_assignments_changed_vs_*`, `frac_trials_concentration_above_0.7`).
5. Concerns: decide from the above together with solver-status counts; text below is not auto-generated.

## Limitations

- Paired CIs are over trials (independent model/expert/capacity/batch seeds on fixed month-7 data); they are descriptive of the policy difference, not statistical guarantees about future data.
- Missing/incomplete trials are excluded pairwise, never imputed; check `trials_complete` and `n_pairs`.
- Policies use soft constraints (original `soft: true`, rho=100); slack is reported in the activity table.
- Differences between policies solved to FEASIBLE rather than OPTIMAL partly reflect solver search.
