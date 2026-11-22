# Capacity-scarcity and exact F0/F1/F2 ablation: experiment report (BAF full, stage: full)

**Status: BLOCKED.** No BAF experiment was run; no BAF number is reported.

## Preflight (read-only integrity audit)

- `/mnt/c/Users/Kumar2_M/Github/FairDefer-f0/results/baf_corrected`: expected 752 files, **missing 750**; problems: none (not reached)
- `/mnt/c/Users/Kumar2_M/Github/FairDefer/results/baf_corrected`: expected 752 files, **missing 750**; problems: none (not reached)
- `/mnt/c/Users/Kumar2_M/Github/FairDefer-eoboot/results/baf_corrected`: expected 752 files, **missing 750**; problems: none (not reached)
- Raw data file `data/raw/Base.csv` present: False.

Required per scenario (150 scenarios at full scale; pilot subset checked): `models/<t##_ar*_l*_j25>/{fitted.joblib, parameters.json, training_complete.json, test_inputs.joblib, evaluation_receipt.json}` plus `frozen.json`, `manifest.json`, all under `results/baf_corrected/` (git-ignored, never committed). The full per-file list is in `preflight_files.csv`. The sealed `raw/*/assignments.parquet` files contain only the selected worker's estimates and cannot substitute for the full N x (J+1) counterfactual matrices; no reconstruction or retraining was attempted.

## Compute feasibility (estimate from saved sealed timings, not a measurement)

| stage | regimes | trials | capacity levels | policies | CPU-hours (low-high) | wall-hours, 1 worker (low) | wall-hours, 2 workers (high) |
|---|---|---|---|---|---|---|---|
| pilot | 2 | 3 | 3 | 6 | 11-14 | 11 | 7 |
| full | 6 | 25 | 3 | 6 | 281-361 | 281 | 180 |

Basis: mean solver seconds per 1000-alert batch in the sealed main/ablation runs (DeCCaF, F1-only, Full); B, D and F bracketed by those means; scarcity may change solve times (untested). The pilot is therefore itself a multi-hour job, and the full grid is a multi-day job on two workers.

## To run once the inputs are restored

```
python scripts/rebuttal_capacity_ablation.py preflight --stage pilot   # must print READY
python scripts/rebuttal_capacity_ablation.py run --stage pilot --workers 1  # ar=0.15/lambda=0.285 and ar=0.05/lambda=0.0114, 3 trials
python scripts/rebuttal_capacity_ablation.py run --stage full --workers 2   # only after the pilot passes the integrity checks and its cost is recorded
```

## Pipeline validation

The harness (capacity scaling, policies A-F, metrics, integrity checks, plots) was validated on an explicit synthetic fixture: `toy_fixture/` (labelled TOY; not BAF evidence) and by `tests/test_rebuttal_capacity_ablation.py`.

## Verified findings

None for BAF.

## Method notes and limitations

- Capacity rescaling: `scale_capacities()` (largest-remainder, proportional, total = floor(fraction x batch size), deterministic, tested). Reference = original generator.
- Under scarcity expert caps shrink, so F2 (cap 0.7 of group size) becomes *more* structurally implied; `f2_structural_redundancy_by_capacity.csv` is recomputed per level. Consequently E-vs-D remains a near-pure F0 contrast and C and D share a feasible set wherever F2 is implied, but D itself is still solved explicitly.
- F0 is soft (slack penalty rho_eo = 100): a constraint contribution (feasible-set restriction) and a penalty contribution (objective term paid only when slack > 0) are separated in `f0_constraint_vs_penalty.csv`.
- Paired CIs are descriptive over trials on one fixed test month with simulated experts; no multiplicity adjustment; intervals withheld when n < 10.
- Solver limit 300 s, one worker, scale 10000 as in the original study; FEASIBLE/UNKNOWN solves are counted and not discarded. Scarcity may change solve times (not yet measured).
- Reference-capacity A/C/E are rerun and compared with the sealed results (`reference_reproduction_check.csv`) as an integrity check.
