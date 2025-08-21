# Submission phase audit: capacities

Planned 600; accounted 600; completed 600; failed 0.

Exact planned identities and original raw values are retained in the write-once phase seal. No failed trial is discarded or imputed. UNKNOWN without an incumbent is not INFEASIBLE.

## Trial coverage and descriptive aggregates

| alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | trials_required | trials_observed | trials_complete | publication_complete | cost_per100_n | cost_per100_missing_n | cost_per100_mean | cost_per100_ci95_half | delta_eo_n | delta_eo_missing_n | delta_eo_mean | delta_eo_ci95_half | delta_def_n | delta_def_missing_n | delta_def_mean | delta_def_ci95_half | delta_cost_n | delta_cost_missing_n | delta_cost_mean | delta_cost_ci95_half | delta_conc_n | delta_conc_missing_n | delta_conc_mean | delta_conc_ci95_half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.949755 | 0.0381556 | 25 | 0 | 0.00782604 | 0.00319042 | 25 | 0 | 0.0688772 | 0.0250315 | 25 | 0 | 0.00126189 | 0.000457679 | 25 | 0 | 0.38308 | 0.0850534 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 0.941224 | 0.0358399 | 25 | 0 | 0.00802606 | 0.00294174 | 25 | 0 | 0.023041 | 0.0030992 | 25 | 0 | 0.00146998 | 0.000480226 | 25 | 0 | 0.372164 | 0.0823168 |
| 0.05 | 0.0114 | age | skewed | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.964487 | 0.0448113 | 25 | 0 | 0.00832624 | 0.00369945 | 25 | 0 | 0.063906 | 0.0243616 | 25 | 0 | 0.00145031 | 0.000508546 | 25 | 0 | 0.410923 | 0.0738503 |
| 0.05 | 0.0114 | age | skewed | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 0.957662 | 0.0391222 | 25 | 0 | 0.00717884 | 0.00310856 | 25 | 0 | 0.0216333 | 0.00370234 | 25 | 0 | 0.0013393 | 0.000491438 | 25 | 0 | 0.389961 | 0.0716445 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.94145 | 0.123447 | 25 | 0 | 0.0379936 | 0.00953382 | 25 | 0 | 0.057675 | 0.0145605 | 25 | 0 | 0.00439574 | 0.00153286 | 25 | 0 | 0.115546 | 0.00957126 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.94394 | 0.120594 | 25 | 0 | 0.0345595 | 0.00958893 | 25 | 0 | 0.0248393 | 0.00295989 | 25 | 0 | 0.00447097 | 0.00149233 | 25 | 0 | 0.114799 | 0.00943407 |
| 0.05 | 0.057 | age | skewed | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 3.02336 | 0.163366 | 25 | 0 | 0.0345819 | 0.00985374 | 25 | 0 | 0.0602851 | 0.0143092 | 25 | 0 | 0.00329721 | 0.00128401 | 25 | 0 | 0.171847 | 0.026126 |
| 0.05 | 0.057 | age | skewed | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 3.0276 | 0.16408 | 25 | 0 | 0.0285506 | 0.00846713 | 25 | 0 | 0.0248224 | 0.00289581 | 25 | 0 | 0.0033501 | 0.00124429 | 25 | 0 | 0.169626 | 0.024748 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 5.46887 | 0.229191 | 25 | 0 | 0.061398 | 0.0144974 | 25 | 0 | 0.0401334 | 0.0142826 | 25 | 0 | 0.00829257 | 0.00264426 | 25 | 0 | 0.100585 | 0.00624233 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 5.4793 | 0.231744 | 25 | 0 | 0.0516894 | 0.0130748 | 25 | 0 | 0.0188347 | 0.00356504 | 25 | 0 | 0.00735525 | 0.00244516 | 25 | 0 | 0.100107 | 0.00611065 |
| 0.05 | 0.285 | age | skewed | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 5.62086 | 0.300308 | 25 | 0 | 0.056336 | 0.0133052 | 25 | 0 | 0.0411057 | 0.0145717 | 25 | 0 | 0.00671417 | 0.00256624 | 25 | 0 | 0.148633 | 0.01748 |
| 0.05 | 0.285 | age | skewed | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 5.6263 | 0.292392 | 25 | 0 | 0.0449723 | 0.0128459 | 25 | 0 | 0.0189255 | 0.00382665 | 25 | 0 | 0.00638092 | 0.00225584 | 25 | 0 | 0.147824 | 0.0174829 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.751059 | 0.0328309 | 25 | 0 | 0.0232876 | 0.00603244 | 25 | 0 | 0.0928029 | 0.0205486 | 25 | 0 | 0.00129945 | 0.000335392 | 25 | 0 | 0.165772 | 0.015382 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 0.744764 | 0.0358193 | 25 | 0 | 0.0187836 | 0.00618856 | 25 | 0 | 0.0233087 | 0.00319202 | 25 | 0 | 0.00134234 | 0.000399759 | 25 | 0 | 0.161527 | 0.0143271 |
| 0.15 | 0.0114 | age | skewed | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.767548 | 0.0374553 | 25 | 0 | 0.02323 | 0.00496378 | 25 | 0 | 0.093315 | 0.0206521 | 25 | 0 | 0.00100283 | 0.00030221 | 25 | 0 | 0.168207 | 0.0190021 |
| 0.15 | 0.0114 | age | skewed | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 0.764794 | 0.0362286 | 25 | 0 | 0.0186929 | 0.00449193 | 25 | 0 | 0.0230419 | 0.00302291 | 25 | 0 | 0.000977643 | 0.000363715 | 25 | 0 | 0.164005 | 0.0165233 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 1.6008 | 0.0688794 | 25 | 0 | 0.0401801 | 0.00880539 | 25 | 0 | 0.0305841 | 0.00771163 | 25 | 0 | 0.00202268 | 0.000609102 | 25 | 0 | 0.11298 | 0.00820297 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.61187 | 0.0736805 | 25 | 0 | 0.0382843 | 0.00839296 | 25 | 0 | 0.0179816 | 0.00312243 | 25 | 0 | 0.00175332 | 0.000585021 | 25 | 0 | 0.112003 | 0.00806973 |
| 0.15 | 0.057 | age | skewed | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 1.70617 | 0.0778957 | 25 | 0 | 0.0460509 | 0.00993494 | 25 | 0 | 0.0331248 | 0.00834665 | 25 | 0 | 0.00196693 | 0.000539931 | 25 | 0 | 0.117364 | 0.00868895 |
| 0.15 | 0.057 | age | skewed | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.70767 | 0.0781182 | 25 | 0 | 0.0417889 | 0.00991136 | 25 | 0 | 0.017672 | 0.00325305 | 25 | 0 | 0.0020649 | 0.000540157 | 25 | 0 | 0.116212 | 0.008371 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.61214 | 0.122972 | 25 | 0 | 0.0763012 | 0.0149372 | 25 | 0 | 0.0781241 | 0.0207014 | 25 | 0 | 0.00261794 | 0.000976391 | 25 | 0 | 0.122583 | 0.00628079 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.62714 | 0.124789 | 25 | 0 | 0.0528063 | 0.0118022 | 25 | 0 | 0.0149771 | 0.00359573 | 25 | 0 | 0.00260008 | 0.000840912 | 25 | 0 | 0.125127 | 0.0064938 |
| 0.15 | 0.285 | age | skewed | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.79078 | 0.13032 | 25 | 0 | 0.0715226 | 0.0128697 | 25 | 0 | 0.0803082 | 0.0216762 | 25 | 0 | 0.00252493 | 0.000888206 | 25 | 0 | 0.125206 | 0.010121 |
| 0.15 | 0.285 | age | skewed | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.80161 | 0.125309 | 25 | 0 | 0.0470288 | 0.0107881 | 25 | 0 | 0.0144334 | 0.0031266 | 25 | 0 | 0.00279095 | 0.000946022 | 25 | 0 | 0.125048 | 0.0105742 |

Each metric reports available n and missing count against the planned 25. Available-case n<25 summaries are descriptive, not complete paired comparisons against n=25. No unequal-coverage superiority claim is authorized.

Two-sided Student-t: mean +/- t(0.975,n-1) * sample_sd(ddof=1)/sqrt(n). n=25 and df=24 for a complete finite metric. Undefined metrics retain missing counts; n<25 is not labelled a complete 25-observation CI. Trials vary simulation, model fitting, validation partition, capacities and batching on the same BAF dataset. These intervals are conditional simulation/training uncertainty, not independently sampled datasets or population-level uncertainty about real human reviewers.

## Solver statuses

{
  "solver_batches": 5240,
  "skipped_scenarios": 0,
  "recorded_status_counts": {
    "OPTIMAL": 5179,
    "FEASIBLE": 61
  },
  "routing_solver_calls": 5240,
  "proven_optimal_batches": 5179,
  "infeasible_batches": 0,
  "infeasible_scenarios": 0,
  "timeout_by_runtime_rule_batches": 59,
  "timeout_by_runtime_rule_scenarios": 50,
  "termination_reason_unknown_batches": 2,
  "termination_reason_unknown_scenarios": 2,
  "nonoptimal_feasible_batches": 61,
  "nonoptimal_feasible_scenarios": 51,
  "unknown_without_incumbent_batches": 0,
  "unknown_without_incumbent_scenarios": 0,
  "model_invalid_batches": 0,
  "model_invalid_scenarios": 0,
  "slack_used_batches": 0,
  "slack_used_scenarios": 0,
  "continuous_violation_batches": 109,
  "continuous_violation_scenarios": 53
}

Timeout flags use recorded runtime at the frozen limit; exact termination cause was not saved. OPTIMAL, FEASIBLE, UNKNOWN and INFEASIBLE remain separate.

## Missing full-trial metrics

Unavailable; no completed supporting artifact.

Replay evidence, per-batch statuses, pairing fingerprints and capacity workloads are in audit/. Expected and realised metrics remain distinct. Positive slack and integer-rounding discrepancies remain in solver_inventory.csv.

This is one included submission phase, not completion of the original full study.
