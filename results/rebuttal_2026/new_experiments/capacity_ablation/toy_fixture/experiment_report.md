# Capacity-scarcity and exact F0/F1/F2 ablation: experiment report (TOY FIXTURE, stage: toy)

> **TOY FIXTURE.** Synthetic data produced only to validate the pipeline (capacity scaling, policies A-F, metrics, plots). Nothing below is BAF evidence.

## Results (complete cases; intervals only where n >= 10)

Trial-policy records: 54; complete: 54; incomplete (reported, not imputed): 0.

| capacity | ar | lambda | policy | n | EO gap | signed TPR gap (g1-g0) | def gap | cost/100 | util | OPT/FEAS/UNK/INF batches |
|---|---|---|---|---|---|---|---|---|---|---|
| cap25 | 0.15 | 0.285 | A | 3/3 | 0.1176 | 0.1176 | 0.3035 | 10.870 | 1.000 | 6/0/0/0 |
| cap25 | 0.15 | 0.285 | B | 3/3 | 0.1100 | 0.1100 | 0.3314 | 10.890 | 1.000 | 6/0/0/0 |
| cap25 | 0.15 | 0.285 | C | 3/3 | 0.0400 | -0.0325 | 0.0251 | 11.247 | 1.000 | 6/0/0/0 |
| cap25 | 0.15 | 0.285 | D | 3/3 | 0.0400 | -0.0325 | 0.0251 | 11.247 | 1.000 | 6/0/0/0 |
| cap25 | 0.15 | 0.285 | E | 3/3 | 0.1293 | 0.1293 | 0.0251 | 12.735 | 1.000 | 6/0/0/0 |
| cap25 | 0.15 | 0.285 | F | 3/3 | 0.1293 | 0.1293 | 0.0251 | 12.735 | 1.000 | 6/0/0/0 |
| cap50 | 0.15 | 0.285 | A | 3/3 | 0.0993 | 0.0560 | 0.4121 | 8.053 | 1.000 | 6/0/0/0 |
| cap50 | 0.15 | 0.285 | B | 3/3 | 0.0892 | 0.0661 | 0.4288 | 7.953 | 1.000 | 6/0/0/0 |
| cap50 | 0.15 | 0.285 | C | 3/3 | 0.0633 | -0.0633 | 0.0223 | 8.549 | 1.000 | 6/0/0/0 |
| cap50 | 0.15 | 0.285 | D | 3/3 | 0.0633 | -0.0633 | 0.0223 | 8.549 | 1.000 | 6/0/0/0 |
| cap50 | 0.15 | 0.285 | E | 3/3 | 0.0474 | 0.0456 | 0.0223 | 9.025 | 1.000 | 6/0/0/0 |
| cap50 | 0.15 | 0.285 | F | 3/3 | 0.0474 | 0.0456 | 0.0223 | 9.025 | 1.000 | 6/0/0/0 |
| reference | 0.15 | 0.285 | A | 3/3 | 0.0278 | 0.0161 | 0.3024 | 5.553 | 1.000 | 6/0/0/0 |
| reference | 0.15 | 0.285 | B | 3/3 | 0.0455 | -0.0242 | 0.3024 | 4.878 | 1.000 | 6/0/0/0 |
| reference | 0.15 | 0.285 | C | 3/3 | 0.0374 | -0.0374 | 0.0266 | 6.128 | 0.998 | 6/0/0/0 |
| reference | 0.15 | 0.285 | D | 3/3 | 0.0374 | -0.0374 | 0.0266 | 6.128 | 0.998 | 6/0/0/0 |
| reference | 0.15 | 0.285 | E | 3/3 | 0.0241 | -0.0153 | 0.0292 | 6.068 | 0.997 | 6/0/0/0 |
| reference | 0.15 | 0.285 | F | 3/3 | 0.0241 | -0.0153 | 0.0292 | 6.068 | 0.997 | 6/0/0/0 |

## Primary paired contrast: E (F0+F1+F2) minus D (F1+F2)

| capacity | ar | lambda | metric | pairs | diff | 95% CI |
|---|---|---|---|---|---|---|
| cap25 | 0.15 | 0.285 | delta_eo | 3/3 | 0.0893 | not reported (n < 10) |
| cap25 | 0.15 | 0.285 | cost_per100 | 3/3 | 1.4882 | not reported (n < 10) |
| cap50 | 0.15 | 0.285 | delta_eo | 3/3 | -0.0159 | not reported (n < 10) |
| cap50 | 0.15 | 0.285 | cost_per100 | 3/3 | 0.4764 | not reported (n < 10) |
| reference | 0.15 | 0.285 | delta_eo | 3/3 | -0.0133 | not reported (n < 10) |
| reference | 0.15 | 0.285 | cost_per100 | 3/3 | -0.0597 | not reported (n < 10) |

Secondary contrast F (F0+F1) minus C (F1) isolates F0 without F2: `paired_comparisons.csv`. Soft-F0 constraint versus penalty: `f0_constraint_vs_penalty.csv`.

## Verified findings

See tables above; all values are read from per-trial CSVs.

## Method notes and limitations

- Capacity rescaling: `scale_capacities()` (largest-remainder, proportional, total = floor(fraction x batch size), deterministic, tested). Reference = original generator.
- Under scarcity expert caps shrink, so F2 (cap 0.7 of group size) becomes *more* structurally implied; `f2_structural_redundancy_by_capacity.csv` is recomputed per level. Consequently E-vs-D remains a near-pure F0 contrast and C and D share a feasible set wherever F2 is implied, but D itself is still solved explicitly.
- F0 is soft (slack penalty rho_eo = 100): a constraint contribution (feasible-set restriction) and a penalty contribution (objective term paid only when slack > 0) are separated in `f0_constraint_vs_penalty.csv`.
- Paired CIs are descriptive over trials on one fixed test month with simulated experts; no multiplicity adjustment; intervals withheld when n < 10.
- Solver limit 300 s, one worker, scale 10000 as in the original study; FEASIBLE/UNKNOWN solves are counted and not discarded. Scarcity may change solve times (not yet measured).
- Reference-capacity A/C/E are rerun and compared with the sealed results (`reference_reproduction_check.csv`) as an integrity check.
