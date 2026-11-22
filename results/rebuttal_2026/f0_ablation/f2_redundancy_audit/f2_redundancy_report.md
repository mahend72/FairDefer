# F2 structural-redundancy audit of the sealed study (read-only)

## Mathematical argument

Let `a[j,i] in {0,1}` be case `j` assigned to expert `i`. C2 gives `sum_j a[j,i] <= H[b,i]`; F2 gives `sum_{j in g} a[j,i] <= floor(0.7 N[b,g])` (routing.py uses `floor(0.7*n_g+1e-9)`, applied per batch, hard, no slack). Since `a >= 0`, `sum_{j in g} a[j,i] <= sum_j a[j,i] <= H[b,i]`. So F2 is implied by C2 in a batch whenever `max_i H[b,i] <= floor(0.7 N[b,g])` for every group `g`; then F2 removes no feasible assignment and cannot change the optimal objective.

## Result

- Batch rows checked (trials complete under both C and E, both methods): **2620**; not implied / unverifiable: **2**.
- **F2 implied by C2 in all paired batches: False.** Smallest margin `floor(0.7 N_g) - max_i H` = -1.
- Saved capacities identical in C and E batches: True; re-derived from the deterministic capacity generator: True.
- Full paired coverage (25 trials x 6 regimes): True.
- Solver statuses over paired batches: {'OPTIMAL': 2604, 'FEASIBLE': 16} (OPTIMAL fraction 0.9939; max gap 2.56e-01).
- Config fields differing between sealed C (`Only Def`) and E (`FairDefer-0.02`): **['concentration', 'eo']**. Solver settings, scale, seeds (`seed_for(trial_seed,'solver',batch)`), hints, rho values, `soft=True`, delta, min_mass shared. Sealed source files match manifest hashes: True.

| ar | lambda | trials | batch rows | implied | min margin | smallest group N | max observed count/cap | C OPT/FEAS | E OPT/FEAS |
|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | 25 | 218 | 218 | 2 | 5 | 0.333 | 109/0 | 109/0 |
| 0.05 | 0.057 | 25 | 232 | 232 | 0 | 2 | 1.000 | 114/2 | 115/1 |
| 0.05 | 0.285 | 25 | 246 | 244 | -1 | 1 | 0.227 | 123/0 | 119/4 |
| 0.15 | 0.0114 | 25 | 630 | 630 | 0 | 2 | 1.000 | 315/0 | 315/0 |
| 0.15 | 0.057 | 25 | 638 | 638 | 8 | 18 | 0.238 | 319/0 | 318/1 |
| 0.15 | 0.285 | 25 | 656 | 656 | 0 | 2 | 1.000 | 326/2 | 322/6 |

## Paired differences, E - C (25 paired trials per regime; paired Student-t 95% CI)

| ar | lambda | metric | pairs | mean diff | 95% CI | excludes 0 |
|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | delta_eo | 25 | 0.0000 | [-0.0009, 0.0009] | False |
| 0.05 | 0.0114 | realised_eo | 25 | 0.0000 | [-0.0009, 0.0009] | False |
| 0.05 | 0.0114 | delta_def | 25 | -0.0003 | [-0.0007, 0.0001] | False |
| 0.05 | 0.0114 | cost_per100 | 25 | 0.0000 | [-0.0067, 0.0067] | False |
| 0.05 | 0.0114 | stream_cost_per100 | 25 | -0.0000 | [-0.0003, 0.0003] | False |
| 0.05 | 0.057 | delta_eo | 25 | -0.0033 | [-0.0067, 0.0002] | False |
| 0.05 | 0.057 | realised_eo | 25 | -0.0033 | [-0.0067, 0.0002] | False |
| 0.05 | 0.057 | delta_def | 25 | -0.0008 | [-0.0027, 0.0011] | False |
| 0.05 | 0.057 | cost_per100 | 25 | 0.0239 | [-0.0152, 0.0631] | False |
| 0.05 | 0.057 | stream_cost_per100 | 25 | 0.0010 | [-0.0006, 0.0027] | False |
| 0.05 | 0.285 | delta_eo | 25 | -0.0160 | [-0.0252, -0.0069] | True |
| 0.05 | 0.285 | realised_eo | 25 | -0.0160 | [-0.0252, -0.0069] | True |
| 0.05 | 0.285 | delta_def | 25 | -0.0015 | [-0.0056, 0.0027] | False |
| 0.05 | 0.285 | cost_per100 | 25 | 0.0381 | [0.0049, 0.0713] | True |
| 0.05 | 0.285 | stream_cost_per100 | 25 | 0.0016 | [0.0002, 0.0030] | True |
| 0.15 | 0.0114 | delta_eo | 25 | -0.0011 | [-0.0019, -0.0003] | True |
| 0.15 | 0.0114 | realised_eo | 25 | -0.0011 | [-0.0019, -0.0003] | True |
| 0.15 | 0.0114 | delta_def | 25 | 0.0005 | [-0.0003, 0.0013] | False |
| 0.15 | 0.0114 | cost_per100 | 25 | 0.0006 | [-0.0031, 0.0042] | False |
| 0.15 | 0.0114 | stream_cost_per100 | 25 | 0.0001 | [-0.0004, 0.0005] | False |
| 0.15 | 0.057 | delta_eo | 25 | -0.0140 | [-0.0200, -0.0080] | True |
| 0.15 | 0.057 | realised_eo | 25 | -0.0140 | [-0.0200, -0.0080] | True |
| 0.15 | 0.057 | delta_def | 25 | 0.0001 | [-0.0020, 0.0022] | False |
| 0.15 | 0.057 | cost_per100 | 25 | 0.0111 | [-0.0052, 0.0274] | False |
| 0.15 | 0.057 | stream_cost_per100 | 25 | 0.0014 | [-0.0007, 0.0035] | False |
| 0.15 | 0.285 | delta_eo | 25 | -0.0288 | [-0.0389, -0.0188] | True |
| 0.15 | 0.285 | realised_eo | 25 | -0.0288 | [-0.0389, -0.0188] | True |
| 0.15 | 0.285 | delta_def | 25 | -0.0054 | [-0.0099, -0.0008] | True |
| 0.15 | 0.285 | cost_per100 | 25 | 0.0169 | [-0.0036, 0.0374] | False |
| 0.15 | 0.285 | stream_cost_per100 | 25 | 0.0022 | [-0.0005, 0.0049] | False |

## Where F2 is not implied

- ar=0.05, lambda=0.285, trial 14, batch 4: only 4 cases (group sizes 3/1); F2 cap for the smaller group is floor(0.7*1)=0 while max expert capacity is 1. This is the final partial batch of the trial (present in both C and E).
- Saved-solution check: F2 violations in any saved C or E assignment: 0 (C solutions violating F2: 0). So F2 does not bind at the solutions actually returned in that batch, but this is a solution-level observation, not a structural implication.

## Sensitivity of E - C (cost, EO) to the non-implied batch and to non-OPTIMAL solves

| subset | ar | lambda | metric | pairs | mean diff | 95% CI |
|---|---|---|---|---|---|---|
| all_paired | 0.05 | 0.0114 | delta_eo | 25 | 0.0000 | [-0.0009, 0.0009] |
| all_paired | 0.05 | 0.0114 | cost_per100 | 25 | 0.0000 | [-0.0067, 0.0067] |
| all_paired | 0.05 | 0.057 | delta_eo | 25 | -0.0033 | [-0.0067, 0.0002] |
| all_paired | 0.05 | 0.057 | cost_per100 | 25 | 0.0239 | [-0.0152, 0.0631] |
| all_paired | 0.05 | 0.285 | delta_eo | 25 | -0.0160 | [-0.0252, -0.0069] |
| all_paired | 0.05 | 0.285 | cost_per100 | 25 | 0.0381 | [0.0049, 0.0713] |
| all_paired | 0.15 | 0.0114 | delta_eo | 25 | -0.0011 | [-0.0019, -0.0003] |
| all_paired | 0.15 | 0.0114 | cost_per100 | 25 | 0.0006 | [-0.0031, 0.0042] |
| all_paired | 0.15 | 0.057 | delta_eo | 25 | -0.0140 | [-0.0200, -0.0080] |
| all_paired | 0.15 | 0.057 | cost_per100 | 25 | 0.0111 | [-0.0052, 0.0274] |
| all_paired | 0.15 | 0.285 | delta_eo | 25 | -0.0288 | [-0.0389, -0.0188] |
| all_paired | 0.15 | 0.285 | cost_per100 | 25 | 0.0169 | [-0.0036, 0.0374] |
| excl_F2_not_implied_trials | 0.05 | 0.0114 | delta_eo | 25 | 0.0000 | [-0.0009, 0.0009] |
| excl_F2_not_implied_trials | 0.05 | 0.0114 | cost_per100 | 25 | 0.0000 | [-0.0067, 0.0067] |
| excl_F2_not_implied_trials | 0.05 | 0.057 | delta_eo | 25 | -0.0033 | [-0.0067, 0.0002] |
| excl_F2_not_implied_trials | 0.05 | 0.057 | cost_per100 | 25 | 0.0239 | [-0.0152, 0.0631] |
| excl_F2_not_implied_trials | 0.05 | 0.285 | delta_eo | 24 | -0.0162 | [-0.0257, -0.0066] |
| excl_F2_not_implied_trials | 0.05 | 0.285 | cost_per100 | 24 | 0.0394 | [0.0048, 0.0740] |
| excl_F2_not_implied_trials | 0.15 | 0.0114 | delta_eo | 25 | -0.0011 | [-0.0019, -0.0003] |
| excl_F2_not_implied_trials | 0.15 | 0.0114 | cost_per100 | 25 | 0.0006 | [-0.0031, 0.0042] |
| excl_F2_not_implied_trials | 0.15 | 0.057 | delta_eo | 25 | -0.0140 | [-0.0200, -0.0080] |
| excl_F2_not_implied_trials | 0.15 | 0.057 | cost_per100 | 25 | 0.0111 | [-0.0052, 0.0274] |
| excl_F2_not_implied_trials | 0.15 | 0.285 | delta_eo | 25 | -0.0288 | [-0.0389, -0.0188] |
| excl_F2_not_implied_trials | 0.15 | 0.285 | cost_per100 | 25 | 0.0169 | [-0.0036, 0.0374] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.05 | 0.0114 | delta_eo | 25 | 0.0000 | [-0.0009, 0.0009] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.05 | 0.0114 | cost_per100 | 25 | 0.0000 | [-0.0067, 0.0067] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.05 | 0.057 | delta_eo | 23 | -0.0031 | [-0.0067, 0.0004] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.05 | 0.057 | cost_per100 | 23 | 0.0215 | [-0.0208, 0.0637] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.05 | 0.285 | delta_eo | 21 | -0.0101 | [-0.0163, -0.0039] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.05 | 0.285 | cost_per100 | 21 | 0.0287 | [-0.0008, 0.0582] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.15 | 0.0114 | delta_eo | 25 | -0.0011 | [-0.0019, -0.0003] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.15 | 0.0114 | cost_per100 | 25 | 0.0006 | [-0.0031, 0.0042] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.15 | 0.057 | delta_eo | 24 | -0.0143 | [-0.0206, -0.0081] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.15 | 0.057 | cost_per100 | 24 | 0.0109 | [-0.0061, 0.0279] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.15 | 0.285 | delta_eo | 20 | -0.0266 | [-0.0380, -0.0152] |
| excl_F2_not_implied_and_nonOPTIMAL_trials | 0.15 | 0.285 | cost_per100 | 20 | 0.0072 | [-0.0055, 0.0199] |

## Interpretation

**Structural redundancy of F2 holds in all but 1 of 1310 paired batches, so it does not hold throughout.** The strict claim 'F2 is mathematically implied by C2 for every batch in the paired comparison' is therefore **not established**, and this audit does not claim that F0 is independently responsible for the E - C difference. What is established: the sealed C and E configurations differ only in F0 (`eo`) and F2 (`concentration`); F2 is implied by C2 in every full-size (1000-case) batch; the single exception is a 4-case tail batch in which neither method assigned any case to a human; and E - C is stable (see sensitivity table) when the affected trial and the trials with non-OPTIMAL solves are excluded. These facts make the F0 reading strongly plausible but the clean isolation (E vs D, or a hard structural argument) still requires either accepting the one-batch exception as immaterial or running the unrun D arm on recovered frozen inputs.


## Limitations

- F0 here is the soft constraint (`soft=True`, rho_eo=100): the EO slack penalty enters the objective, so the isolated effect is that of soft F0 with its penalty, not a hard EO constraint.
- Redundant constraints can change CP-SAT's presolve/search path; with 100% OPTIMAL solves the optimal *objective* is unaffected, but which of several equal-objective optima is returned is not guaranteed identical. Realised metrics are held-out outcomes under simulated experts and are not implied by the expected-cost optimum.
- Paired CIs are descriptive over 25 independent trials on one fixed month-7 test set, not statistical guarantees; no multiplicity correction across 6 regimes x metrics.
- Only saved evidence was used: no models loaded, no solver run, no predictions reconstructed. Group counts and assignments come from saved `assignments.parquet`; capacities from saved `solver.json`.
- Scope: age grouping, balanced capacities, batch size 1000, 25 experts, as in the sealed main/ablation runs.
