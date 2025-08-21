# Submission phase audit: scalability

Planned 500; accounted 500; completed 500; failed 0.

Exact planned identities and original raw values are retained in the write-once phase seal. No failed trial is discarded or imputed. UNKNOWN without an incumbent is not INFEASIBLE.

## Trial coverage and descriptive aggregates

| alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | trials_required | trials_observed | trials_complete | publication_complete | cost_per100_n | cost_per100_missing_n | cost_per100_mean | cost_per100_ci95_half | delta_eo_n | delta_eo_missing_n | delta_eo_mean | delta_eo_ci95_half | delta_def_n | delta_def_missing_n | delta_def_mean | delta_def_ci95_half | delta_cost_n | delta_cost_missing_n | delta_cost_mean | delta_cost_ci95_half | delta_conc_n | delta_conc_missing_n | delta_conc_mean | delta_conc_ci95_half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.15 | 0.057 | age | balanced | 50 | 5 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.00504 | 0.790824 | 20 | 5 | 0.22 | 0.149305 | 25 | 0 | 0.0169737 | 0.00332526 | 25 | 0 | 0.0201349 | 0.0100497 | 25 | 0 | 0.436573 | 0.035561 |
| 0.15 | 0.057 | age | balanced | 50 | 10 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.02616 | 0.787783 | 20 | 5 | 0.258333 | 0.168375 | 25 | 0 | 0.0153222 | 0.00349307 | 25 | 0 | 0.0225104 | 0.00973889 | 25 | 0 | 0.289008 | 0.022989 |
| 0.15 | 0.057 | age | balanced | 50 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.03776 | 0.646622 | 20 | 5 | 0.2975 | 0.14368 | 25 | 0 | 0.0142222 | 0.00339055 | 25 | 0 | 0.0256001 | 0.00869753 | 25 | 0 | 0.151308 | 0.0161174 |
| 0.15 | 0.057 | age | balanced | 50 | 50 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 2.20192 | 0.967664 | 20 | 5 | 0.209167 | 0.138278 | 25 | 0 | 0.0200125 | 0.00311934 | 25 | 0 | 0.0270931 | 0.0130058 | 25 | 0 | 0.0741275 | 0.00576737 |
| 0.15 | 0.057 | age | balanced | 100 | 5 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.73892 | 0.498088 | 25 | 0 | 0.190589 | 0.107384 | 25 | 0 | 0.0110579 | 0.00309284 | 25 | 0 | 0.0159657 | 0.00675491 | 25 | 0 | 0.417784 | 0.0286756 |
| 0.15 | 0.057 | age | balanced | 100 | 10 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.78616 | 0.495333 | 25 | 0 | 0.158481 | 0.0691819 | 25 | 0 | 0.015342 | 0.00393774 | 25 | 0 | 0.0170302 | 0.00580841 | 25 | 0 | 0.267511 | 0.0204675 |
| 0.15 | 0.057 | age | balanced | 100 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.60128 | 0.386884 | 25 | 0 | 0.193242 | 0.0695417 | 25 | 0 | 0.0151417 | 0.0037891 | 25 | 0 | 0.0195708 | 0.00693258 | 25 | 0 | 0.132499 | 0.0112217 |
| 0.15 | 0.057 | age | balanced | 100 | 50 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.679 | 0.672206 | 25 | 0 | 0.142333 | 0.0622919 | 25 | 0 | 0.0132411 | 0.00373788 | 25 | 0 | 0.0137989 | 0.00667942 | 25 | 0 | 0.0755516 | 0.00440244 |
| 0.15 | 0.057 | age | balanced | 200 | 5 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.89726 | 0.357377 | 25 | 0 | 0.153311 | 0.0572488 | 25 | 0 | 0.0165543 | 0.00356018 | 25 | 0 | 0.014816 | 0.00678265 | 25 | 0 | 0.407534 | 0.0347625 |
| 0.15 | 0.057 | age | balanced | 200 | 10 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.65072 | 0.287754 | 25 | 0 | 0.169615 | 0.0534023 | 25 | 0 | 0.0163621 | 0.00344295 | 25 | 0 | 0.0146328 | 0.00398301 | 25 | 0 | 0.265187 | 0.0214446 |
| 0.15 | 0.057 | age | balanced | 200 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.599 | 0.287501 | 25 | 0 | 0.160338 | 0.0536657 | 25 | 0 | 0.0178543 | 0.00293669 | 25 | 0 | 0.0142799 | 0.00462238 | 25 | 0 | 0.127501 | 0.0100307 |
| 0.15 | 0.057 | age | balanced | 200 | 50 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.59672 | 0.32299 | 25 | 0 | 0.123419 | 0.0377829 | 25 | 0 | 0.021321 | 0.00213581 | 25 | 0 | 0.013068 | 0.00403759 | 25 | 0 | 0.0796061 | 0.00385737 |
| 0.15 | 0.057 | age | balanced | 500 | 5 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.95446 | 0.200385 | 25 | 0 | 0.117643 | 0.0305845 | 25 | 0 | 0.0189803 | 0.00332335 | 25 | 0 | 0.00999112 | 0.00321903 | 25 | 0 | 0.388685 | 0.0298875 |
| 0.15 | 0.057 | age | balanced | 500 | 10 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.72398 | 0.229994 | 25 | 0 | 0.0804911 | 0.0215922 | 25 | 0 | 0.0214388 | 0.0025028 | 25 | 0 | 0.00751698 | 0.002869 | 25 | 0 | 0.252804 | 0.0163301 |
| 0.15 | 0.057 | age | balanced | 500 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.60306 | 0.191263 | 25 | 0 | 0.100005 | 0.0342585 | 25 | 0 | 0.0202561 | 0.00318294 | 25 | 0 | 0.00729907 | 0.00233449 | 25 | 0 | 0.121714 | 0.00822466 |
| 0.15 | 0.057 | age | balanced | 500 | 50 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.55942 | 0.174109 | 25 | 0 | 0.0918185 | 0.0280425 | 25 | 0 | 0.0214686 | 0.00351776 | 25 | 0 | 0.00960458 | 0.00226991 | 25 | 0 | 0.0680258 | 0.00344467 |
| 0.15 | 0.057 | age | balanced | 1000 | 5 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.99125 | 0.173733 | 25 | 0 | 0.0794493 | 0.0216435 | 25 | 0 | 0.02221 | 0.0029662 | 25 | 0 | 0.00686122 | 0.00202627 | 25 | 0 | 0.38081 | 0.0387919 |
| 0.15 | 0.057 | age | balanced | 1000 | 10 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.68361 | 0.155617 | 25 | 0 | 0.0518237 | 0.0186191 | 25 | 0 | 0.0226245 | 0.00251731 | 25 | 0 | 0.00696754 | 0.00199286 | 25 | 0 | 0.263204 | 0.0202773 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.53003 | 0.145216 | 25 | 0 | 0.054896 | 0.0197986 | 25 | 0 | 0.0191087 | 0.00341679 | 25 | 0 | 0.00619354 | 0.00174673 | 25 | 0 | 0.119623 | 0.00953186 |
| 0.15 | 0.057 | age | balanced | 1000 | 50 | FairDefer-0.05 | 25 | 25 | 25 | True | 25 | 0 | 1.53289 | 0.144767 | 25 | 0 | 0.0585357 | 0.0177871 | 25 | 0 | 0.0219477 | 0.00332216 | 25 | 0 | 0.00418684 | 0.00153529 | 25 | 0 | 0.0697607 | 0.0043064 |

Each metric reports available n and missing count against the planned 25. Available-case n<25 summaries are descriptive, not complete paired comparisons against n=25. No unequal-coverage superiority claim is authorized.

Two-sided Student-t: mean +/- t(0.975,n-1) * sample_sd(ddof=1)/sqrt(n). n=25 and df=24 for a complete finite metric. Undefined metrics retain missing counts; n<25 is not labelled a complete 25-observation CI. Trials vary simulation, model fitting, validation partition, capacities and batching on the same BAF dataset. These intervals are conditional simulation/training uncertainty, not independently sampled datasets or population-level uncertainty about real human reviewers.

## Solver statuses

{
  "solver_batches": 500,
  "skipped_scenarios": 0,
  "recorded_status_counts": {
    "OPTIMAL": 459,
    "FEASIBLE": 41
  },
  "routing_solver_calls": 500,
  "proven_optimal_batches": 459,
  "infeasible_batches": 0,
  "infeasible_scenarios": 0,
  "timeout_by_runtime_rule_batches": 40,
  "timeout_by_runtime_rule_scenarios": 40,
  "termination_reason_unknown_batches": 1,
  "termination_reason_unknown_scenarios": 1,
  "nonoptimal_feasible_batches": 41,
  "nonoptimal_feasible_scenarios": 41,
  "unknown_without_incumbent_batches": 0,
  "unknown_without_incumbent_scenarios": 0,
  "model_invalid_batches": 0,
  "model_invalid_scenarios": 0,
  "slack_used_batches": 0,
  "slack_used_scenarios": 0,
  "continuous_violation_batches": 12,
  "continuous_violation_scenarios": 12
}

Timeout flags use recorded runtime at the frozen limit; exact termination cause was not saved. OPTIMAL, FEASIBLE, UNKNOWN and INFEASIBLE remain separate.

## Missing full-trial metrics

Unavailable; no completed supporting artifact.

Replay evidence, per-batch statuses, pairing fingerprints and capacity workloads are in audit/. Expected and realised metrics remain distinct. Positive slack and integer-rounding discrepancies remain in solver_inventory.csv.

This is one included submission phase, not completion of the original full study.
