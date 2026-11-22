# Fairness-aware baseline and fairness–utility frontier: status BLOCKED

**Neither experiment was run. No baseline, frontier, runtime or solver-status results exist, and none are claimed.**

## Why: the frozen inputs do not support counterfactual rerouting
Evidence: `input_integrity.json`, `frozen_input_hashes.csv`, `required_input_availability.csv`. Reproduce with `scripts/fair_baseline_inventory.py`. It is read-only, with no CP-SAT and no training.

- The sealed main-stage artifacts are intact: all 4800 files of 1200 scenarios match the manifest hashes (manifest SHA-256 `0836fe30…2e69`).
- Each `assignments.parquet` row holds one case with only the **selected** worker's `estimated_fn`, `estimated_fp` and `expected_cost` (max 1 row per case). Any other worker's estimates for that case are not recorded, so the cost matrix needed to re-allocate cases (new baseline or FairDefer with another tolerance) cannot be reconstructed.
- The generator of those matrices (fitted models, calibrations, raw BAF data `data/raw/Base.csv`, per-worker bundles) is absent from all three local checkouts (`FairDefer`, `FairDefer-eoboot`, `FairDefer-f0`). Regenerating them would require retraining, and substituting the toy `results/validation/TOY_NOT_BAF.csv` or synthetic experts would not be a BAF comparison. Both are excluded by the task rules.
- `ortools` is not importable in this environment, so the CP-SAT frontier could not be solved here even with the inputs.
- Validation-split tuning of the baseline's hyper-parameters (month 6) is likewise impossible: no validation-split predictions are saved.

## What was done
- Branch `experiment/fair-baseline-frontier` created from `rebuttal/eo-bootstrap`. Existing uncommitted calibration-audit files were left untouched; the committed conditional-bootstrap work is unchanged. No sealed result, manuscript or earlier output was modified.
- **Heuristic baseline implemented, not evaluated**: `scripts/fair_heuristic_baseline.py` ("FairSwap"), with `tests/test_fair_heuristic_baseline.py` (4 tests pass: capacity feasibility, cost-budget respect, non-increasing EO gap, determinism, recovery of the min-cost solution at zero penalty). The tests use toy random arrays only and say nothing about performance on BAF.
  - Method: Hungarian min-cost capacity-feasible assignment, then capacity-preserving moves and pairwise swaps that reduce the expected-TPR (F0) gap under a cost-increase cap. It is operationally distinct from FairDefer's joint CP-SAT model.
  - It is an independent heuristic, **not a published method**. I did not verify that any published fairness-aware deferral method matches this frozen setting, and I make no claim that one does. Matching one would need the same per-worker inputs that are missing.

## Not produced
Per-scenario results, matched comparison table, frontier plot, runtime/solver-status report, dominated/non-dominated analysis, EO-violation frequencies.

## What is needed to unblock
The per-worker matrices (N × (J+1) `fn`, `fp`, `p_hat`) for each scenario and batch, or the pipeline artifacts to regenerate them without retraining (frozen models, calibrators, expert tables, `data/raw/Base.csv`), plus validation-split equivalents, and a working `ortools`. A pilot would then tune FairSwap's `mu`, `cost_budget` and `eps` on validation only, and run a pre-specified EO-tolerance grid including the submitted setting. Uncertainty would be computed with case-level clustering, since trials share about 94% of cases.

## Does this provide valid additional evidence of FairDefer's advantage?
**No.** No new comparison was completed, so there is no new evidence for or against FairDefer from these experiments. Existing sealed results are unchanged.
