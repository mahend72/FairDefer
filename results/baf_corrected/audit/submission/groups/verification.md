# Submission phase audit: groups

Planned 600; accounted 600; completed 600; failed 0.

Exact planned identities and original raw values are retained in the write-once phase seal. No failed trial is discarded or imputed. UNKNOWN without an incumbent is not INFEASIBLE.

## Trial coverage and descriptive aggregates

| alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | trials_required | trials_observed | trials_complete | publication_complete | cost_per100_n | cost_per100_missing_n | cost_per100_mean | cost_per100_ci95_half | delta_eo_n | delta_eo_missing_n | delta_eo_mean | delta_eo_ci95_half | delta_def_n | delta_def_missing_n | delta_def_mean | delta_def_ci95_half | delta_cost_n | delta_cost_missing_n | delta_cost_mean | delta_cost_ci95_half | delta_conc_n | delta_conc_missing_n | delta_conc_mean | delta_conc_ci95_half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.949755 | 0.0381556 | 25 | 0 | 0.00782604 | 0.00319042 | 25 | 0 | 0.0688622 | 0.0250306 | 25 | 0 | 0.00126189 | 0.000457679 | 25 | 0 | 0.383677 | 0.0856245 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 0.941224 | 0.0358399 | 25 | 0 | 0.00802606 | 0.00294174 | 25 | 0 | 0.023041 | 0.0030992 | 25 | 0 | 0.00146998 | 0.000480226 | 25 | 0 | 0.372164 | 0.0823168 |
| 0.05 | 0.0114 | synthetic | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.949733 | 0.0381464 | 25 | 0 | 0.0110329 | 0.00344385 | 25 | 0 | 0.0400659 | 0.0119231 | 25 | 0 | 0.00202443 | 0.000677158 | 25 | 0 | 0.33468 | 0.0634132 |
| 0.05 | 0.0114 | synthetic | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 0.948187 | 0.0393477 | 25 | 0 | 0.0103202 | 0.00343982 | 25 | 0 | 0.0120733 | 0.00276849 | 25 | 0 | 0.00200852 | 0.000673585 | 25 | 0 | 0.329965 | 0.0670547 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.94145 | 0.123447 | 25 | 0 | 0.0379936 | 0.00953382 | 25 | 0 | 0.057675 | 0.0145605 | 25 | 0 | 0.00439574 | 0.00153286 | 25 | 0 | 0.115546 | 0.00957126 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.94388 | 0.12061 | 25 | 0 | 0.0345595 | 0.00958893 | 25 | 0 | 0.0248393 | 0.00295989 | 25 | 0 | 0.00447012 | 0.00149257 | 25 | 0 | 0.114799 | 0.00943407 |
| 0.05 | 0.057 | synthetic | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.94145 | 0.123447 | 25 | 0 | 0.0338933 | 0.0101465 | 25 | 0 | 0.0271317 | 0.00720764 | 25 | 0 | 0.00622052 | 0.00189185 | 25 | 0 | 0.101562 | 0.0082442 |
| 0.05 | 0.057 | synthetic | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.94429 | 0.125886 | 25 | 0 | 0.0313332 | 0.00985964 | 25 | 0 | 0.00823651 | 0.00209621 | 25 | 0 | 0.00618864 | 0.00178063 | 25 | 0 | 0.101713 | 0.00814132 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 5.46887 | 0.229191 | 25 | 0 | 0.061398 | 0.0144974 | 25 | 0 | 0.0401334 | 0.0142826 | 25 | 0 | 0.00829257 | 0.00264426 | 25 | 0 | 0.100585 | 0.00624233 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 5.4793 | 0.231744 | 25 | 0 | 0.0516894 | 0.0130748 | 25 | 0 | 0.0188347 | 0.00356504 | 25 | 0 | 0.00735525 | 0.00244516 | 25 | 0 | 0.100107 | 0.00611065 |
| 0.05 | 0.285 | synthetic | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 5.46887 | 0.229191 | 25 | 0 | 0.0498528 | 0.0181522 | 25 | 0 | 0.0235851 | 0.00660822 | 25 | 0 | 0.0111488 | 0.0034066 | 25 | 0 | 0.0896113 | 0.00739838 |
| 0.05 | 0.285 | synthetic | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 5.47269 | 0.235742 | 25 | 0 | 0.0549702 | 0.0165396 | 25 | 0 | 0.00799068 | 0.00215529 | 25 | 0 | 0.0110449 | 0.00351596 | 25 | 0 | 0.0894993 | 0.00701653 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.751059 | 0.0328309 | 25 | 0 | 0.0232876 | 0.00603244 | 25 | 0 | 0.0928029 | 0.0205486 | 25 | 0 | 0.00129945 | 0.000335392 | 25 | 0 | 0.165772 | 0.015382 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 0.744764 | 0.0358193 | 25 | 0 | 0.0187836 | 0.00618856 | 25 | 0 | 0.0233087 | 0.00319202 | 25 | 0 | 0.00134234 | 0.000399759 | 25 | 0 | 0.161527 | 0.0143271 |
| 0.15 | 0.0114 | synthetic | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.751059 | 0.0328309 | 25 | 0 | 0.0158091 | 0.00532267 | 25 | 0 | 0.0397108 | 0.00829454 | 25 | 0 | 0.00135985 | 0.000450556 | 25 | 0 | 0.122024 | 0.00828895 |
| 0.15 | 0.0114 | synthetic | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 0.745924 | 0.0346877 | 25 | 0 | 0.0147845 | 0.00480716 | 25 | 0 | 0.011759 | 0.00179914 | 25 | 0 | 0.00130325 | 0.000449186 | 25 | 0 | 0.124242 | 0.00912282 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 1.6008 | 0.0688794 | 25 | 0 | 0.0401801 | 0.00880539 | 25 | 0 | 0.0305841 | 0.00771163 | 25 | 0 | 0.00202268 | 0.000609102 | 25 | 0 | 0.11298 | 0.00820297 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.61152 | 0.0735599 | 25 | 0 | 0.0382259 | 0.00842899 | 25 | 0 | 0.0179789 | 0.00312109 | 25 | 0 | 0.0017572 | 0.000587256 | 25 | 0 | 0.112001 | 0.00806813 |
| 0.15 | 0.057 | synthetic | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 1.6008 | 0.0688794 | 25 | 0 | 0.0288581 | 0.0104134 | 25 | 0 | 0.0138304 | 0.00391172 | 25 | 0 | 0.00305385 | 0.000748632 | 25 | 0 | 0.0853969 | 0.00555465 |
| 0.15 | 0.057 | synthetic | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.60617 | 0.0738614 | 25 | 0 | 0.0281404 | 0.0105929 | 25 | 0 | 0.00722486 | 0.00165109 | 25 | 0 | 0.00301733 | 0.000771435 | 25 | 0 | 0.0849878 | 0.00546514 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.61214 | 0.122972 | 25 | 0 | 0.0763012 | 0.0149372 | 25 | 0 | 0.0781241 | 0.0207014 | 25 | 0 | 0.00261794 | 0.000976391 | 25 | 0 | 0.122583 | 0.00628079 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.62723 | 0.12478 | 25 | 0 | 0.0528063 | 0.0118022 | 25 | 0 | 0.0149859 | 0.00359678 | 25 | 0 | 0.00260136 | 0.00084045 | 25 | 0 | 0.125125 | 0.00649282 |
| 0.15 | 0.285 | synthetic | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.61214 | 0.122972 | 25 | 0 | 0.0452603 | 0.010177 | 25 | 0 | 0.0394803 | 0.0121878 | 25 | 0 | 0.00398545 | 0.00115469 | 25 | 0 | 0.0969998 | 0.00611937 |
| 0.15 | 0.285 | synthetic | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.62163 | 0.123336 | 25 | 0 | 0.0420765 | 0.0100991 | 25 | 0 | 0.00888268 | 0.00251668 | 25 | 0 | 0.00402458 | 0.00124567 | 25 | 0 | 0.0981722 | 0.00611689 |

Each metric reports available n and missing count against the planned 25. Available-case n<25 summaries are descriptive, not complete paired comparisons against n=25. No unequal-coverage superiority claim is authorized.

Two-sided Student-t: mean +/- t(0.975,n-1) * sample_sd(ddof=1)/sqrt(n). n=25 and df=24 for a complete finite metric. Undefined metrics retain missing counts; n<25 is not labelled a complete 25-observation CI. Trials vary simulation, model fitting, validation partition, capacities and batching on the same BAF dataset. These intervals are conditional simulation/training uncertainty, not independently sampled datasets or population-level uncertainty about real human reviewers.

## Solver statuses

{
  "solver_batches": 5240,
  "skipped_scenarios": 0,
  "recorded_status_counts": {
    "OPTIMAL": 5217,
    "FEASIBLE": 23
  },
  "routing_solver_calls": 5240,
  "proven_optimal_batches": 5217,
  "infeasible_batches": 0,
  "infeasible_scenarios": 0,
  "timeout_by_runtime_rule_batches": 23,
  "timeout_by_runtime_rule_scenarios": 15,
  "termination_reason_unknown_batches": 0,
  "termination_reason_unknown_scenarios": 0,
  "nonoptimal_feasible_batches": 23,
  "nonoptimal_feasible_scenarios": 15,
  "unknown_without_incumbent_batches": 0,
  "unknown_without_incumbent_scenarios": 0,
  "model_invalid_batches": 0,
  "model_invalid_scenarios": 0,
  "slack_used_batches": 0,
  "slack_used_scenarios": 0,
  "continuous_violation_batches": 62,
  "continuous_violation_scenarios": 33
}

Timeout flags use recorded runtime at the frozen limit; exact termination cause was not saved. OPTIMAL, FEASIBLE, UNKNOWN and INFEASIBLE remain separate.

## Missing full-trial metrics

Unavailable; no completed supporting artifact.

Replay evidence, per-batch statuses, pairing fingerprints and capacity workloads are in audit/. Expected and realised metrics remain distinct. Positive slack and integer-rounding discrepancies remain in solver_inventory.csv.

This is one included submission phase, not completion of the original full study.
