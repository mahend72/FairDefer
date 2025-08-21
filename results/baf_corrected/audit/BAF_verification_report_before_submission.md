# BAF verification report

Status: INCOMPLETE — not eligible for empirical manuscript replacement.

## 1. Scenario coverage

Expected 13400; observed 0; complete 0; failed 0; missing 13400.
Full missing identities, input mismatches and statuses: `pairing_verification.json`. Missing is not counted as successful or as an observed solver failure. No deliberate scenario skips are permitted (skipped=0). Missing scenarios remain missing, not silently classified as skipped.
Model-training scenarios required before test unlock: 225. Evaluation scenario counts denote individual trial-policy conditions, not training pipelines or individual solver batches.

## 2. Solver infeasibilities and time limits

{}
Every attempt, including FEASIBLE (not proven optimal), UNKNOWN, INFEASIBLE and MODEL_INVALID, is retained in `solver_attempts.csv`. Time-limit flags compare recorded runtime to the limit; nonoptimal status alone cannot establish the precise termination cause.

## 3–4. Test alerts and prevalence

Frozen numerical threshold, not a quota. Validation-selection score quantile uses method='higher', and ties are included (score >= threshold). Requested ar is not assumed to be the achieved test rate. `test_alerts.csv` retains requested/realised rates, counts, threshold and prevalence for every trial/model regime.

Pending final evaluation; no held-out prevalence has been calculated by this report.

## 5. Main 25-trial results

Pending; no numerical BAF main result is available.

## 6. Paired comparisons

Pairing is checked from shared frozen bundles, saved expert observations, deterministic case order, groups, seeds and per-batch capacities before win rates. WorkerRates intentionally substitutes constant error estimates; FR changes the automated decision rule. Neither obtains additional observations. Identical toy assignments are only a software test.

Unavailable; no completed supporting artifact.

## 7. EO reliability

Unavailable; no completed supporting artifact.

## 8. Group calibration

Unavailable; no completed supporting artifact.

## 13. Measured scalability

Unavailable; no completed supporting artifact.

## 9. Ablations

Unavailable; no completed supporting artifact.

## 10. Group-definition sensitivity

Unavailable; no completed supporting artifact.

## 11. Capacity sensitivity

Unavailable; no completed supporting artifact.

## 12. Pareto analysis

All grid points and paired contrasts: `../processed/pareto.csv`. The following are nondominated mean contrasts; no test-selected configuration is deployed.

Unavailable; no completed supporting artifact.

## 14. Confidence intervals and trial variation

Two-sided Student-t: mean +/- t(0.975,n-1) * sample_sd(ddof=1)/sqrt(n). n=25 and df=24 for a complete finite metric. Undefined metrics retain missing counts; n<25 is not labelled a complete 25-observation CI. Trials vary simulation, model fitting, validation partition, capacities and batching on the same BAF dataset. These intervals are conditional simulation/training uncertainty, not independently sampled datasets or population-level uncertainty about real human reviewers.

Purpose-derived trial seeds vary LightGBM/Optuna, month-6 selection/calibration split, synthetic expert characteristics and keyed decisions, restricted expert observations, batch permutation, capacity realization, random routing, solver search and synthetic grouping. BAF rows, temporal roles, age cutoff, cost ratios, fairness grid and seed derivation are fixed. Solver wall-clock limits can add hardware-dependent incumbent variation. Exact seeds and fitted parameters are in each model's parameters.json and the run manifest.

## 15. Contradictions and unsupported claims

| Manuscript claim | Existing manuscript value | Generated BAF value | Difference | Supported? | Artifact |
|---|---|---|---|---|---|
| main cost: ar=0.05, lambda=0.0114, FR | 0.96 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.0114, OC | 0.96 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.0114, Random | 0.8 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.0114, Random (95% CI half-width) | 0.08 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, OvA | 0.84 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.0114, OvA (95% CI half-width) | 0.06 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, DeCCaF | 0.79 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.0114, DeCCaF (95% CI half-width) | 0.04 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, FairDefer-0.02 | 0.8 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.0114, FairDefer-0.02 (95% CI half-width) | 0.05 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, FairDefer-0.05 | 0.79 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.0114, FairDefer-0.05 (95% CI half-width) | 0.04 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, FR | 4.79 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.057, OC | 4.58 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.057, Random | 4 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.057, Random (95% CI half-width) | 0.2 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, OvA | 3.63 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.057, OvA (95% CI half-width) | 0.07 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, DeCCaF | 3.4 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.057, DeCCaF (95% CI half-width) | 0.04 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, FairDefer-0.02 | 3.45 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.057, FairDefer-0.02 (95% CI half-width) | 0.05 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, FairDefer-0.05 | 3.41 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.057, FairDefer-0.05 (95% CI half-width) | 0.04 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, FR | 23.95 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.285, OC | 14.08 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.285, Random | 12.2 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.285, Random (95% CI half-width) | 0.2 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, OvA | 11.13 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.285, OvA (95% CI half-width) | 0.04 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, DeCCaF | 10.2 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.285, DeCCaF (95% CI half-width) | 0.2 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, FairDefer-0.02 | 10.5 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.285, FairDefer-0.02 (95% CI half-width) | 0.22 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, FairDefer-0.05 | 10.25 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.05, lambda=0.285, FairDefer-0.05 (95% CI half-width) | 0.21 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, FR | 1.05 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.0114, OC | 1.07 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.0114, Random | 0.87 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.0114, Random (95% CI half-width) | 0.05 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, OvA | 0.87 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.0114, OvA (95% CI half-width) | 0.02 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, DeCCaF | 0.74 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.0114, DeCCaF (95% CI half-width) | 0.03 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, FairDefer-0.02 | 0.76 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.0114, FairDefer-0.02 (95% CI half-width) | 0.03 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, FairDefer-0.05 | 0.75 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.0114, FairDefer-0.05 (95% CI half-width) | 0.03 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, FR | 5.27 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.057, OC | 4.01 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.057, Random | 3.5 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.057, Random (95% CI half-width) | 0.1 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, OvA | 3.55 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.057, OvA (95% CI half-width) | 0.03 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, DeCCaF | 3.19 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.057, DeCCaF (95% CI half-width) | 0.03 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, FairDefer-0.02 | 3.25 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.057, FairDefer-0.02 (95% CI half-width) | 0.04 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, FairDefer-0.05 | 3.2 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.057, FairDefer-0.05 (95% CI half-width) | 0.03 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, FR | 26.36 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.285, OC | 6.93 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.285, Random | 6 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.285, Random (95% CI half-width) | 0.1 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, OvA | 5.23 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.285, OvA (95% CI half-width) | 0.08 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, DeCCaF | 4.85 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.285, DeCCaF (95% CI half-width) | 0.09 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, FairDefer-0.02 | 4.95 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.285, FairDefer-0.02 (95% CI half-width) | 0.1 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, FairDefer-0.05 | 4.87 | NA | NA | UNSUPPORTED: no generated BAF result | NA |
| main cost: ar=0.15, lambda=0.285, FairDefer-0.05 (95% CI half-width) | 0.09 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/summary.csv |
| expected EO closely tracks realised EO | closely tracks | Pending | Descriptive correlations; no prespecified closeness criterion | NOT CERTIFIED | results/baf_corrected/processed/eo_reliability.csv |
| Paired win fraction vs OvA, ar=0.05, lambda=0.0114 | 0.52 | NA | NA | DISCREPANCY / pending | results/baf_corrected/audit/paired_comparisons.csv |
| Paired win fraction vs OvA, ar=0.05, lambda=0.057 | 0.76 | NA | NA | DISCREPANCY / pending | results/baf_corrected/audit/paired_comparisons.csv |
| Paired win fraction vs OvA, ar=0.05, lambda=0.285 | 0.96 | NA | NA | DISCREPANCY / pending | results/baf_corrected/audit/paired_comparisons.csv |
| Paired win fraction vs OvA, ar=0.15, lambda=0.0114 | 0.84 | NA | NA | DISCREPANCY / pending | results/baf_corrected/audit/paired_comparisons.csv |
| Paired win fraction vs OvA, ar=0.15, lambda=0.057 | 1 | NA | NA | DISCREPANCY / pending | results/baf_corrected/audit/paired_comparisons.csv |
| Paired win fraction vs OvA, ar=0.15, lambda=0.285 | 0.96 | NA | NA | DISCREPANCY / pending | results/baf_corrected/audit/paired_comparisons.csv |
| Runtime N=50, J=5, runtime_median | 0.08 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=5, runtime_p95 | 0.12 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=5, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=10, runtime_median | 0.15 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=10, runtime_p95 | 0.22 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=10, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=25, runtime_median | 0.42 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=25, runtime_p95 | 0.65 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=25, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=50, runtime_median | 1.2 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=50, runtime_p95 | 1.85 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=50, J=50, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=5, runtime_median | 0.12 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=5, runtime_p95 | 0.18 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=5, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=10, runtime_median | 0.25 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=10, runtime_p95 | 0.38 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=10, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=25, runtime_median | 0.85 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=25, runtime_p95 | 1.3 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=25, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=50, runtime_median | 2.8 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=50, runtime_p95 | 4.2 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=100, J=50, gap_median | 0.002 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=5, runtime_median | 0.22 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=5, runtime_p95 | 0.35 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=5, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=10, runtime_median | 0.48 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=10, runtime_p95 | 0.75 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=10, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=25, runtime_median | 1.95 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=25, runtime_p95 | 3.1 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=25, gap_median | 0.001 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=50, runtime_median | 6.5 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=50, runtime_p95 | 10.5 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=200, J=50, gap_median | 0.008 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=5, runtime_median | 0.65 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=5, runtime_p95 | 1.05 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=5, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=10, runtime_median | 1.5 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=10, runtime_p95 | 2.4 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=10, gap_median | 0.001 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=25, runtime_median | 5.8 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=25, runtime_p95 | 9.2 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=25, gap_median | 0.005 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=50, runtime_median | 22 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=50, runtime_p95 | 35 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=500, J=50, gap_median | 0.025 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=5, runtime_median | 1.5 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=5, runtime_p95 | 2.5 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=5, gap_median | 0 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=10, runtime_median | 3.8 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=10, runtime_p95 | 6.5 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=10, gap_median | 0.003 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=25, runtime_median | 14.5 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=25, runtime_p95 | 24 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=25, gap_median | 0.012 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=50, runtime_median | 58 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=50, runtime_p95 | 95 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| Runtime N=1000, J=50, gap_median | 0.04 | NA | NA | UNSUPPORTED: pending | results/baf_corrected/processed/runtime.csv |
| tab:cost_fairness_tradeoff: \textsc{DeCCaF} (no fairness) & none & 4.85 & 0.15 & 0.12 & 0.08 & 0.85 \\ | 4.85 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{DeCCaF} (no fairness) & none & 4.85 & 0.15 & 0.12 & 0.08 & 0.85 \\ | 0.15 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{DeCCaF} (no fairness) & none & 4.85 & 0.15 & 0.12 & 0.08 & 0.85 \\ | 0.12 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{DeCCaF} (no fairness) & none & 4.85 & 0.15 & 0.12 & 0.08 & 0.85 \\ | 0.08 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{DeCCaF} (no fairness) & none & 4.85 & 0.15 & 0.12 & 0.08 & 0.85 \\ | 0.85 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.02$) & slack & 5.10 & 0.02 & 0.02 & 0.02 & 0.60 \\ | 0.02 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.02$) & slack & 5.10 & 0.02 & 0.02 & 0.02 & 0.60 \\ | 5.10 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.02$) & slack & 5.10 & 0.02 & 0.02 & 0.02 & 0.60 \\ | 0.02 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.02$) & slack & 5.10 & 0.02 & 0.02 & 0.02 & 0.60 \\ | 0.02 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.02$) & slack & 5.10 & 0.02 & 0.02 & 0.02 & 0.60 \\ | 0.02 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.02$) & slack & 5.10 & 0.02 & 0.02 & 0.02 & 0.60 \\ | 0.60 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.05$) & slack & 5.01 & 0.05 & 0.05 & 0.04 & 0.70 \\ | 0.05 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.05$) & slack & 5.01 & 0.05 & 0.05 & 0.04 & 0.70 \\ | 5.01 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.05$) & slack & 5.01 & 0.05 & 0.05 & 0.04 & 0.70 \\ | 0.05 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.05$) & slack & 5.01 & 0.05 & 0.05 & 0.04 & 0.70 \\ | 0.05 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.05$) & slack & 5.01 & 0.05 & 0.05 & 0.04 & 0.70 \\ | 0.04 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: \textsc{FairDefer} ($\epsilon_{EO}{=}0.05$) & slack & 5.01 & 0.05 & 0.05 & 0.04 & 0.70 \\ | 0.70 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: OvA & n/a & 5.23 & 0.20 & 0.18 & 0.12 & 0.90 \\ | 5.23 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: OvA & n/a & 5.23 & 0.20 & 0.18 & 0.12 & 0.90 \\ | 0.20 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: OvA & n/a & 5.23 & 0.20 & 0.18 & 0.12 & 0.90 \\ | 0.18 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: OvA & n/a & 5.23 & 0.20 & 0.18 & 0.12 & 0.90 \\ | 0.12 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:cost_fairness_tradeoff: OvA & n/a & 5.23 & 0.20 & 0.18 & 0.12 & 0.90 \\ | 0.90 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.21 \pm 0.12$ & $0.18 \pm 0.03$ & $0.25 \pm 0.05$ & $0.22 \pm 0.04$ \\ | 4.21 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.21 \pm 0.12$ & $0.18 \pm 0.03$ & $0.25 \pm 0.05$ & $0.22 \pm 0.04$ \\ | 0.12 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.21 \pm 0.12$ & $0.18 \pm 0.03$ & $0.25 \pm 0.05$ & $0.22 \pm 0.04$ \\ | 0.18 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.21 \pm 0.12$ & $0.18 \pm 0.03$ & $0.25 \pm 0.05$ & $0.22 \pm 0.04$ \\ | 0.03 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.21 \pm 0.12$ & $0.18 \pm 0.03$ & $0.25 \pm 0.05$ & $0.22 \pm 0.04$ \\ | 0.25 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.21 \pm 0.12$ & $0.18 \pm 0.03$ & $0.25 \pm 0.05$ & $0.22 \pm 0.04$ \\ | 0.05 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.21 \pm 0.12$ & $0.18 \pm 0.03$ & $0.25 \pm 0.05$ & $0.22 \pm 0.04$ \\ | 0.22 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.21 \pm 0.12$ & $0.18 \pm 0.03$ & $0.25 \pm 0.05$ & $0.22 \pm 0.04$ \\ | 0.04 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 0.05 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 4.25 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 0.11 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 0.05 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 0.01 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 0.09 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 0.02 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 0.07 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.25 \pm 0.11}$ & $\mathbf{0.05 \pm 0.01}$ & $\mathbf{0.09 \pm 0.02}$ & $\mathbf{0.07 \pm 0.02}$ \\ | 0.02 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.85 \pm 0.15$ & $0.32 \pm 0.06$ & $0.41 \pm 0.07$ & $0.38 \pm 0.06$ \\ | 4.85 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.85 \pm 0.15$ & $0.32 \pm 0.06$ & $0.41 \pm 0.07$ & $0.38 \pm 0.06$ \\ | 0.15 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.85 \pm 0.15$ & $0.32 \pm 0.06$ & $0.41 \pm 0.07$ & $0.38 \pm 0.06$ \\ | 0.32 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.85 \pm 0.15$ & $0.32 \pm 0.06$ & $0.41 \pm 0.07$ & $0.38 \pm 0.06$ \\ | 0.06 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.85 \pm 0.15$ & $0.32 \pm 0.06$ & $0.41 \pm 0.07$ & $0.38 \pm 0.06$ \\ | 0.41 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.85 \pm 0.15$ & $0.32 \pm 0.06$ & $0.41 \pm 0.07$ & $0.38 \pm 0.06$ \\ | 0.07 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.85 \pm 0.15$ & $0.32 \pm 0.06$ & $0.41 \pm 0.07$ & $0.38 \pm 0.06$ \\ | 0.38 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{DeCCaF} & $4.85 \pm 0.15$ & $0.32 \pm 0.06$ & $0.41 \pm 0.07$ & $0.38 \pm 0.06$ \\ | 0.06 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 0.05 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 4.90 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 0.14 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 0.06 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 0.02 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 0.11 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 0.03 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 0.09 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:group_def: & \textsc{FairDefer} ($\epsilon_{EO}=0.05$) & $\mathbf{4.90 \pm 0.14}$ & $\mathbf{0.06 \pm 0.02}$ & $\mathbf{0.11 \pm 0.03}$ & $\mathbf{0.09 \pm 0.03}$ \\ | 0.03 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:eo_reliability_short: Young  & 0.015 & 0.092 & -- & -- \\ | 0.015 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:eo_reliability_short: Young  & 0.015 & 0.092 & -- & -- \\ | 0.092 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:eo_reliability_short: Senior & 0.018 & 0.089 & -- & -- \\ | 0.018 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:eo_reliability_short: Senior & 0.018 & 0.089 & -- & -- \\ | 0.089 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:eo_reliability_short: Agreement (all batches) & -- & -- & 0.91 & 0.89 \\ | 0.91 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:eo_reliability_short: Agreement (all batches) & -- & -- & 0.91 & 0.89 \\ | 0.89 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: None (\textsc{DeCCaF}) & -- & -- & -- & \textbf{3.19} & \textbf{0.152} & \textbf{0.083} & \textbf{0.201} \\ | 3.19 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: None (\textsc{DeCCaF}) & -- & -- & -- & \textbf{3.19} & \textbf{0.152} & \textbf{0.083} & \textbf{0.201} \\ | 0.152 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: None (\textsc{DeCCaF}) & -- & -- & -- & \textbf{3.19} & \textbf{0.152} & \textbf{0.083} & \textbf{0.201} \\ | 0.083 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: None (\textsc{DeCCaF}) & -- & -- & -- & \textbf{3.19} & \textbf{0.152} & \textbf{0.083} & \textbf{0.201} \\ | 0.201 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Def & \checkmark & -- & -- & 3.32 & 0.018 & 0.080 & 0.195 \\ | 3.32 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Def & \checkmark & -- & -- & 3.32 & 0.018 & 0.080 & 0.195 \\ | 0.018 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Def & \checkmark & -- & -- & 3.32 & 0.018 & 0.080 & 0.195 \\ | 0.080 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Def & \checkmark & -- & -- & 3.32 & 0.018 & 0.080 & 0.195 \\ | 0.195 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Cost & -- & \checkmark & -- & 3.35 & 0.145 & 0.015 & 0.190 \\ | 3.35 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Cost & -- & \checkmark & -- & 3.35 & 0.145 & 0.015 & 0.190 \\ | 0.145 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Cost & -- & \checkmark & -- & 3.35 & 0.145 & 0.015 & 0.190 \\ | 0.015 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Cost & -- & \checkmark & -- & 3.35 & 0.145 & 0.015 & 0.190 \\ | 0.190 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Conc & -- & -- & \checkmark & 3.28 & 0.148 & 0.079 & 0.022 \\ | 3.28 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Conc & -- & -- & \checkmark & 3.28 & 0.148 & 0.079 & 0.022 \\ | 0.148 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Conc & -- & -- & \checkmark & 3.28 & 0.148 & 0.079 & 0.022 \\ | 0.079 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: Only Conc & -- & -- & \checkmark & 3.28 & 0.148 & 0.079 & 0.022 \\ | 0.022 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: All (\textsc{FairDefer}) & \checkmark & \checkmark & \checkmark & \textbf{3.42} & \textbf{0.016} & \textbf{0.012} & \textbf{0.019} \\ | 3.42 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: All (\textsc{FairDefer}) & \checkmark & \checkmark & \checkmark & \textbf{3.42} & \textbf{0.016} & \textbf{0.012} & \textbf{0.019} \\ | 0.016 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: All (\textsc{FairDefer}) & \checkmark & \checkmark & \checkmark & \textbf{3.42} & \textbf{0.016} & \textbf{0.012} & \textbf{0.019} \\ | 0.012 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| tab:ablation: All (\textsc{FairDefer}) & \checkmark & \checkmark & \checkmark & \textbf{3.42} & \textbf{0.016} & \textbf{0.012} & \textbf{0.019} \\ | 0.019 | Not uniquely scenario-mapped | Not identifiable | UNSUPPORTED AS WRITTEN | results/baf_corrected/audit/manuscript_before_results.tex |
| Secondary trade-off/group/ablation numeric claims | See immutable manuscript snapshot and all_numeric_tokens.csv | results/baf_corrected/processed/summary.csv | Original complete scenario/aggregation not uniquely specified | UNSUPPORTED AS WRITTEN; generated values must identify their exact scenario | results/baf_corrected/processed/summary.csv |
| Existing calibration claims | See immutable manuscript snapshot and all_numeric_tokens.csv | results/baf_corrected/processed/calibration_summary.csv | Original complete scenario/aggregation not uniquely specified | UNSUPPORTED AS WRITTEN; generated values must identify their exact scenario | results/baf_corrected/processed/calibration_summary.csv |
| We evaluate the end-to-end alert--review pipeline using realised misclassification cost per 100 alerts, $E[C]/100$, and fairness at both the outcome and routing levels. Across scenarios, \textsc{DeCCaF} provides the utility-optimal global assignment under capacities, while \textsc{FairDefer} trades a small increase in $E[C]/100$ for substantial reductions in EO gap $\Delta_{\mathrm{EO}}$ and routing disparities $\Delta_{\mathrm{def}},\Delta_{\mathrm{cost}},\Delta_{\mathrm{conc}}$. Unless stated otherwise, we report mean $\pm$ 95\% CI over 25 trials. | 100; 100; 100; 95; 25 | See scenario-specific numerical comparisons and generated tables | Qualitative interpretation is not numerically identifiable without a prespecified criterion | NOT CERTIFIED AS WRITTEN; replace with evidence-bounded description | results/baf_corrected/audit/manuscript_before_results.tex |
| As per Table \ref{tab:main_costs_merged}, \textsc{DeCCaF} gives the lowest cost in every setting because it only focuses on accuracy/cost and does not enforce fairness. \textsc{FairDefer} stays very close to \textsc{DeCCaF}: the cost increase is small, which means we can add fairness constraints without losing much performance. As expected, the stricter fairness setting ($\epsilon_{EO}{=}0.02$) is slightly more expensive than the looser one ($\epsilon_{EO}{=}0.05$), because it restricts how we can route cases to experts. Compared to the pointwise baseline \textsc{OvA}, \textsc{FairDefer} ($\epsilon_{EO}{=}0.05$) wins in most settings (win-rates $0.76$--$1.00$ in 5 out of 6 cases), and is about the same in the easiest setting ($0.52$), showing that global batch routing is usually better than making decisions one case at a time—especially when alert load is higher and capacities matter. | 0.02; 0.05; 0.05; 0.76; 1.00; 5; 6; 0.52 | See scenario-specific numerical comparisons and generated tables | Qualitative interpretation is not numerically identifiable without a prespecified criterion | NOT CERTIFIED AS WRITTEN; replace with evidence-bounded description | results/baf_corrected/audit/manuscript_before_results.tex |
| Table~\ref{tab:cost_fairness_tradeoff} reports the fairness--utility trade-off. Relative to utility-only \textsc{DeCCaF}, \textsc{FairDefer} reduces the realized EO gap $\Delta_{\mathrm{EO}}$ and routing disparities $\Delta_{\mathrm{def}}$ and $\Delta_{\mathrm{cost}}$, while also lowering expert dominance as measured by $\Delta_{\mathrm{conc}}$. Tighter EO tolerance (e.g., $\epsilon_{\mathrm{EO}}{=}0.02$) yields stronger disparity reductions at a modest cost increase; loosening the tolerance (e.g., $\epsilon_{\mathrm{EO}}{=}0.05$) recovers utility while preserving most routing-level gains. In contrast, pointwise \textsc{OvA} typically exhibits both higher cost and larger disparities, highlighting the benefit of global optimization under capacities. | 0.02; 0.05 | See scenario-specific numerical comparisons and generated tables | Qualitative interpretation is not numerically identifiable without a prespecified criterion | NOT CERTIFIED AS WRITTEN; replace with evidence-bounded description | results/baf_corrected/audit/manuscript_before_results.tex |
| To summarize the trade-off surface, we sweep $\varepsilon_{\mathrm{def}}\in\{0,0.02,0.05,0.10\}$, $\varepsilon_{\mathrm{cost}}\in\{0,0.02,0.05,0.10\}$, and $\alpha_{\mathrm{consult}}\in\{0.5,0.7,0.9,1.0\}$ and plot a Pareto frontier (Fig.~\ref{fig:pareto}). The x-axis is the normalized cost increase $\Delta C=(E[C]/100 - E[C]_{\textsc{DeCCaF}}/100)/(E[C]_{\textsc{DeCCaF}}/100)$. The y-axis is a composite routing-fairness improvement score $\mathrm{FI}=\frac{1}{3}\sum_{m\in\{\mathrm{def,cost,conc}\}}\frac{\Delta_m^{\textsc{DeCCaF}}-\Delta_m}{\Delta_m^{\textsc{DeCCaF}}+\epsilon}$. The frontier exhibits steep initial gains (mild constraints yield large fairness improvements at small cost) followed by diminishing returns. | 0; 0.02; 0.05; 0.10; 0; 0.02; 0.05; 0.10; 0.5; 0.7; 0.9; 1.0; 100; 100; 100; 1; 3 | See scenario-specific numerical comparisons and generated tables | Qualitative interpretation is not numerically identifiable without a prespecified criterion | NOT CERTIFIED AS WRITTEN; replace with evidence-bounded description | results/baf_corrected/audit/manuscript_before_results.tex |
| Table~\ref{tab:group_def} shows that \textsc{FairDefer} improves routing-level fairness consistently under both proxy age-bin groups and stress-test synthetic groups. Under age bins, \textsc{FairDefer} reduces deferral disparity from $0.18$ to $0.05$, cost disparity from $0.25$ to $0.09$, and consultation concentration from $0.22$ to $0.07$, while increasing cost only marginally ($4.21 \rightarrow 4.25$). The same pattern holds under synthetic groups, where disparities are larger for \textsc{DeCCaF} (e.g., $\Delta_{\mathrm{def}}{=}0.32$, $\Delta_{\mathrm{cost}}{=}0.41$, $\Delta_{\mathrm{conc}}{=}0.38$) and \textsc{FairDefer} sharply reduces them ($0.06$, $0.11$, $0.09$ respectively) with a small utility increase ($4.85 \rightarrow 4.90$). Overall, the gains indicate that the proposed routing safeguards are not tied to a particular proxy attribute and remain effective under more imbalanced, adversarial group compositions. | 0.18; 0.05; 0.25; 0.09; 0.22; 0.07; 4.21; 4.25; 0.32; 0.41; 0.38; 0.06; 0.11; 0.09; 4.85; 4.90 | See scenario-specific numerical comparisons and generated tables | Qualitative interpretation is not numerically identifiable without a prespecified criterion | NOT CERTIFIED AS WRITTEN; replace with evidence-bounded description | results/baf_corrected/audit/manuscript_before_results.tex |
| Table~\ref{tab:ablation} isolates the contribution of each routing safeguard. Starting from the utility-optimal \textsc{DeCCaF} baseline, enforcing \emph{only} deferral parity sharply reduces deferral disparity ($\Delta_{\mathrm{def}}: 0.152 \rightarrow 0.018$) with a modest cost increase ($E[C]/100: 3.19 \rightarrow 3.32$), but leaves cost disparity largely unchanged ($\Delta_{\mathrm{cost}}\approx 0.08$). Enforcing \emph{only} cost parity primarily reduces cost disparity ($\Delta_{\mathrm{cost}}: 0.083 \rightarrow 0.015$) while keeping deferral disparity high ($\Delta_{\mathrm{def}}\approx 0.145$), indicating that these safeguards address complementary failure modes. Enforcing \emph{only} group-to-expert caps dramatically reduces consultation concentration ($\Delta_{\mathrm{conc}}: 0.201 \rightarrow 0.022$) with limited impact on deferral/cost disparities. Combining all three constraints yields the most balanced routing behavior, simultaneously achieving low disparities in deferral and cost ($\Delta_{\mathrm{def}}{=}0.016$, $\Delta_{\mathrm{cost}}{=}0.012$) and low concentration ($\Delta_{\mathrm{conc}}{=}0.019$), at the expected price of higher cost ($E[C]/100{=}3.42$), consistent with a controllable fairness--utility trade-off. | 0.152; 0.018; 100; 3.19; 3.32; 0.08; 0.083; 0.015; 0.145; 0.201; 0.022; 0.016; 0.012; 0.019; 100; 3.42 | See scenario-specific numerical comparisons and generated tables | Qualitative interpretation is not numerically identifiable without a prespecified criterion | NOT CERTIFIED AS WRITTEN; replace with evidence-bounded description | results/baf_corrected/audit/manuscript_before_results.tex |
| Table~\ref{tab:runtime_scaling} reports CP-SAT solve-time scaling as a function of batch size $N_b$ and team size $J$. Runtime increases smoothly with both dimensions: for small instances (e.g., $N_b\le 200$, $J\le 25$) solves complete in under a few seconds, while the largest setting ($N_b{=}1000$, $J{=}50$) remains under two minutes at the median (58\,s; p95 95\,s). Across all settings, CP-SAT typically proves optimality (gap $=0\%$) for small and medium instances, and returns near-optimal solutions for larger instances, with modest gaps that grow with problem size (up to 4\% at $N_b{=}1000$, $J{=}50$). Overall, these results indicate that global batchwise routing is computationally practical for periodic decisioning, and that imposing a time limit yields feasible assignments with small optimality loss in the hardest regimes. | 200; 25; 1000; 50; 58; 95; 95; 0; 4; 1000; 50 | See scenario-specific numerical comparisons and generated tables | Qualitative interpretation is not numerically identifiable without a prespecified criterion | NOT CERTIFIED AS WRITTEN; replace with evidence-bounded description | results/baf_corrected/audit/manuscript_before_results.tex |
| Experiments on the BAF fraud dataset under temporal drift with a simulated pool of heterogeneous experts show that \textsc{FairDefer} improves the fairness--utility trade-off over pointwise deferral and utility-only global routing, substantially reducing EO and routing disparities with only a modest increase in expected cost. | qualitative performance assertion | summary.csv; eo_reliability.csv; runtime.csv | No prespecified meaning of modest, substantial or practical | NOT CERTIFIED AS WRITTEN; replace with measured evidence | results/baf_corrected/processed |
| On BAF under temporal drift with simulated experts, \textsc{FairDefer} reduces outcome and routing disparities with only modest cost increase and practical CP-SAT runtimes. | qualitative performance assertion | summary.csv; eo_reliability.csv; runtime.csv | No prespecified meaning of modest, substantial or practical | NOT CERTIFIED AS WRITTEN; replace with measured evidence | results/baf_corrected/processed |

## Expected versus realised quantities

Raw assignments retain p_hat, estimated_fn/fp and expected_cost. Batch/trial CSVs retain expected_assignment_cost separately from realised cost_per100, expected_eo separately from realised_eo/delta_eo, and realised delta_cost. CP-SAT objective includes scaled rounding and possible slack penalties and is not realised cost. Replay checks recompute actual decisions/cost and expected cost separately. Side-by-side values are in expected_and_realised_trials.csv. Reliability compares the same expected-mass-eligible groups; undefined gaps/correlations stay NA.

## Reproduction and publication gate

Configuration, data, frozen model and input hashes: manifest.json, frozen.json and input_evidence_sha256.json. Verifier/scripts/test hashes are saved separately. Publication requires complete exact scenario coverage, verified pair inputs, this comparison, and the full test suite run after all experimental stages. Missing IJCAI assets/toolchain remain a separate compilation blocker.

### month_statistics.csv

Unavailable; no completed supporting artifact.

### split_statistics.csv

Unavailable; no completed supporting artifact.

## Solver outcome and slack inventory

| solver_batches | skipped_scenarios | infeasible_batches | infeasible_scenarios | timeout_by_runtime_rule_batches | timeout_by_runtime_rule_scenarios | termination_reason_unknown_batches | termination_reason_unknown_scenarios | nonoptimal_feasible_batches | nonoptimal_feasible_scenarios | slack_used_batches | slack_used_scenarios | continuous_violation_batches | continuous_violation_scenarios |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
Counts are reported both by batch and by scenario; categories overlap. A feasible nonoptimal scenario is not discarded. Full logs, including partial scenarios without trial.csv, are in [solver_inventory.csv](solver_inventory.csv). Continuous violations are measured against the configured expected constraints, not against realised EO. The frozen solver does not store an explicit termination-cause enum: runtime-at-limit counts are an operational classification, and unresolved termination reasons are shown separately rather than hidden.

## Temporal provenance and immutable hashes

Upstream model/encoder: months 0–3. Downstream automatic/HEM encoders/models: months 4–5. Tuning, calibration and alert-threshold selection: month 6 only. Fairness configurations were declared before evaluation. Test: month 7 only.
The verifier checks model encoder fit IDs, expert-observation months, saved fit provenance, global freeze and evaluation receipts, and reproduces thresholds from month-6 scores. Final no-leakage certification is pending completion of the frozen pipeline and artifact checks.
This is a code/artifact audit, not an operating-system-level attestation of every possible data access.
Manifest SHA256: `8afe690297512f340f47578031868723d1b1e6395a5095d40fd0b536b3d2df69`. BAF SHA256: `7bf10a37ce07e72e14c1b09e5efee3d27261baff4facc7da767b0474dcf9b809`.
Frozen pipeline SHA256: `PENDING`. All model, observation, source, input and raw-output hashes are enumerated in input_evidence_sha256.json; scripts/tests are hashed in baf_verification_certificate.json.

## Appendix: every main trial

Unavailable; no completed supporting artifact.
