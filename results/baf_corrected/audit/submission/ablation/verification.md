# Submission phase audit: ablation

Planned 750; accounted 750; completed 745; failed 5.

Exact planned identities and original raw values are retained in the write-once phase seal. No failed trial is discarded or imputed. UNKNOWN without an incumbent is not INFEASIBLE.

## Trial coverage and descriptive aggregates

| alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | trials_required | trials_observed | trials_complete | publication_complete | cost_per100_n | cost_per100_missing_n | cost_per100_mean | cost_per100_ci95_half | delta_eo_n | delta_eo_missing_n | delta_eo_mean | delta_eo_ci95_half | delta_def_n | delta_def_missing_n | delta_def_mean | delta_def_ci95_half | delta_cost_n | delta_cost_missing_n | delta_cost_mean | delta_cost_ci95_half | delta_conc_n | delta_conc_missing_n | delta_conc_mean | delta_conc_ci95_half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | All | 25 | 25 | 25 | True | 25 | 0 | 0.942133 | 0.0363687 | 25 | 0 | 0.00764339 | 0.00298721 | 25 | 0 | 0.0229994 | 0.00310175 | 25 | 0 | 0.00139643 | 0.000484886 | 25 | 0 | 0.371445 | 0.0825158 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.949755 | 0.0381556 | 25 | 0 | 0.00782604 | 0.00319042 | 25 | 0 | 0.0689214 | 0.0250344 | 25 | 0 | 0.00126138 | 0.000457394 | 25 | 0 | 0.38298 | 0.0849596 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | Only Conc | 25 | 25 | 25 | True | 25 | 0 | 0.949755 | 0.0381556 | 25 | 0 | 0.00782604 | 0.00319042 | 25 | 0 | 0.068978 | 0.0250341 | 25 | 0 | 0.00126236 | 0.000457376 | 25 | 0 | 0.383018 | 0.0849447 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | Only Cost | 25 | 25 | 24 | False | 24 | 1 | 0.94837 | 0.0378316 | 24 | 1 | 0.00814501 | 0.00320478 | 24 | 1 | 0.071346 | 0.025676 | 24 | 1 | 0.00132323 | 0.000461785 | 24 | 1 | 0.388609 | 0.0912184 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | Only Def | 25 | 25 | 25 | True | 25 | 0 | 0.941285 | 0.0358498 | 25 | 0 | 0.00778909 | 0.00298669 | 25 | 0 | 0.0233354 | 0.00295972 | 25 | 0 | 0.00139671 | 0.000486597 | 25 | 0 | 0.372834 | 0.0831656 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | All | 25 | 25 | 25 | True | 25 | 0 | 2.94776 | 0.122318 | 25 | 0 | 0.0343224 | 0.0096819 | 25 | 0 | 0.0247856 | 0.0029992 | 25 | 0 | 0.00456043 | 0.00149342 | 25 | 0 | 0.114654 | 0.00944275 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.94145 | 0.123447 | 25 | 0 | 0.0379936 | 0.00953382 | 25 | 0 | 0.057675 | 0.0145605 | 25 | 0 | 0.00439574 | 0.00153286 | 25 | 0 | 0.115546 | 0.00957126 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | Only Conc | 25 | 25 | 25 | True | 25 | 0 | 2.94497 | 0.123278 | 25 | 0 | 0.0383124 | 0.00979063 | 25 | 0 | 0.0577435 | 0.0145845 | 25 | 0 | 0.00450527 | 0.00154757 | 25 | 0 | 0.115676 | 0.00955967 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | Only Cost | 25 | 25 | 25 | True | 25 | 0 | 2.93105 | 0.122662 | 25 | 0 | 0.0382376 | 0.009321 | 25 | 0 | 0.0579177 | 0.014492 | 25 | 0 | 0.00438732 | 0.0014875 | 25 | 0 | 0.11557 | 0.00946741 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | Only Def | 25 | 25 | 25 | True | 25 | 0 | 2.93862 | 0.119555 | 25 | 0 | 0.0342869 | 0.00970512 | 25 | 0 | 0.0248236 | 0.00294652 | 25 | 0 | 0.00457611 | 0.00148126 | 25 | 0 | 0.114899 | 0.00944137 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | All | 25 | 25 | 23 | False | 23 | 2 | 5.38784 | 0.236065 | 23 | 2 | 0.055933 | 0.0153925 | 23 | 2 | 0.0206673 | 0.00381431 | 23 | 2 | 0.00820017 | 0.00250604 | 23 | 2 | 0.101443 | 0.00629255 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 5.46887 | 0.229191 | 25 | 0 | 0.061398 | 0.0144974 | 25 | 0 | 0.0401334 | 0.0142826 | 25 | 0 | 0.00829257 | 0.00264426 | 25 | 0 | 0.100585 | 0.00624233 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | Only Conc | 25 | 25 | 25 | True | 25 | 0 | 5.46887 | 0.229191 | 25 | 0 | 0.061398 | 0.0144974 | 25 | 0 | 0.0401334 | 0.0142826 | 25 | 0 | 0.00829257 | 0.00264426 | 25 | 0 | 0.100585 | 0.00624233 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | Only Cost | 25 | 25 | 25 | True | 25 | 0 | 5.46995 | 0.235232 | 25 | 0 | 0.0613218 | 0.0141642 | 25 | 0 | 0.0401115 | 0.0142462 | 25 | 0 | 0.00813807 | 0.00268518 | 25 | 0 | 0.100697 | 0.00623589 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | Only Def | 25 | 25 | 25 | True | 25 | 0 | 5.46083 | 0.233979 | 25 | 0 | 0.0556924 | 0.0136796 | 25 | 0 | 0.0198605 | 0.00376667 | 25 | 0 | 0.00764431 | 0.00226746 | 25 | 0 | 0.100346 | 0.00604382 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | All | 25 | 25 | 25 | True | 25 | 0 | 0.746229 | 0.0346119 | 25 | 0 | 0.0187537 | 0.00606053 | 25 | 0 | 0.023346 | 0.00317603 | 25 | 0 | 0.00131907 | 0.000390796 | 25 | 0 | 0.160883 | 0.0144142 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 0.751059 | 0.0328309 | 25 | 0 | 0.0232876 | 0.00603244 | 25 | 0 | 0.0928029 | 0.0205486 | 25 | 0 | 0.00129945 | 0.000335392 | 25 | 0 | 0.165772 | 0.015382 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | Only Conc | 25 | 25 | 25 | True | 25 | 0 | 0.751563 | 0.0344344 | 25 | 0 | 0.022673 | 0.00585384 | 25 | 0 | 0.0925197 | 0.0205062 | 25 | 0 | 0.00126642 | 0.000322429 | 25 | 0 | 0.166152 | 0.0152861 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | Only Cost | 25 | 25 | 25 | True | 25 | 0 | 0.748209 | 0.0344119 | 25 | 0 | 0.0232177 | 0.00594176 | 25 | 0 | 0.0938621 | 0.0207373 | 25 | 0 | 0.00128436 | 0.000334893 | 25 | 0 | 0.16623 | 0.0152339 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | Only Def | 25 | 25 | 25 | True | 25 | 0 | 0.744551 | 0.0347838 | 25 | 0 | 0.018903 | 0.00619441 | 25 | 0 | 0.0233656 | 0.00315086 | 25 | 0 | 0.00134975 | 0.000396956 | 25 | 0 | 0.161193 | 0.014334 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | All | 25 | 25 | 25 | True | 25 | 0 | 1.60824 | 0.0723533 | 25 | 0 | 0.040723 | 0.00855693 | 25 | 0 | 0.0183781 | 0.00289639 | 25 | 0 | 0.00181413 | 0.000545446 | 25 | 0 | 0.112235 | 0.00796581 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 1.6008 | 0.0688794 | 25 | 0 | 0.0401801 | 0.00880539 | 25 | 0 | 0.0305841 | 0.00771163 | 25 | 0 | 0.00202268 | 0.000609102 | 25 | 0 | 0.11298 | 0.00820297 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | Only Conc | 25 | 25 | 25 | True | 25 | 0 | 1.60047 | 0.0693731 | 25 | 0 | 0.0402921 | 0.00876742 | 25 | 0 | 0.0306213 | 0.00771714 | 25 | 0 | 0.002025 | 0.000608149 | 25 | 0 | 0.113009 | 0.00819974 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | Only Cost | 25 | 25 | 25 | True | 25 | 0 | 1.60414 | 0.0711434 | 25 | 0 | 0.0403171 | 0.00809152 | 25 | 0 | 0.0307267 | 0.00768391 | 25 | 0 | 0.00192288 | 0.000592567 | 25 | 0 | 0.113022 | 0.00820129 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | Only Def | 25 | 25 | 25 | True | 25 | 0 | 1.60952 | 0.0730065 | 25 | 0 | 0.0408976 | 0.00839547 | 25 | 0 | 0.0184686 | 0.00287225 | 25 | 0 | 0.00180869 | 0.000543622 | 25 | 0 | 0.112381 | 0.00798498 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | All | 25 | 25 | 24 | False | 24 | 1 | 2.62519 | 0.129782 | 24 | 1 | 0.0646012 | 0.014072 | 24 | 1 | 0.0216957 | 0.00324127 | 24 | 1 | 0.00261899 | 0.0009372 | 24 | 1 | 0.126563 | 0.00666606 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 25 | 25 | 25 | True | 25 | 0 | 2.61214 | 0.122972 | 25 | 0 | 0.0763012 | 0.0149372 | 25 | 0 | 0.0781241 | 0.0207014 | 25 | 0 | 0.00261794 | 0.000976391 | 25 | 0 | 0.122583 | 0.00628079 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | Only Conc | 25 | 25 | 25 | True | 25 | 0 | 2.61297 | 0.123371 | 25 | 0 | 0.0758611 | 0.0147123 | 25 | 0 | 0.0781624 | 0.0206641 | 25 | 0 | 0.00256157 | 0.000982625 | 25 | 0 | 0.122586 | 0.00629324 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | Only Cost | 25 | 25 | 24 | False | 24 | 1 | 2.62793 | 0.124677 | 24 | 1 | 0.0764473 | 0.0150393 | 24 | 1 | 0.0751453 | 0.0205912 | 24 | 1 | 0.00268668 | 0.000953369 | 24 | 1 | 0.122637 | 0.00662894 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | Only Def | 25 | 25 | 25 | True | 25 | 0 | 2.61506 | 0.124697 | 25 | 0 | 0.0634685 | 0.0138084 | 25 | 0 | 0.0219428 | 0.00310898 | 25 | 0 | 0.00269202 | 0.000890614 | 25 | 0 | 0.1264 | 0.00650337 |

Each metric reports available n and missing count against the planned 25. Available-case n<25 summaries are descriptive, not complete paired comparisons against n=25. No unequal-coverage superiority claim is authorized.

Two-sided Student-t: mean +/- t(0.975,n-1) * sample_sd(ddof=1)/sqrt(n). n=25 and df=24 for a complete finite metric. Undefined metrics retain missing counts; n<25 is not labelled a complete 25-observation CI. Trials vary simulation, model fitting, validation partition, capacities and batching on the same BAF dataset. These intervals are conditional simulation/training uncertainty, not independently sampled datasets or population-level uncertainty about real human reviewers.

## Solver statuses

{
  "solver_batches": 6550,
  "skipped_scenarios": 0,
  "recorded_status_counts": {
    "OPTIMAL": 6515,
    "UNKNOWN": 14,
    "FEASIBLE": 21
  },
  "routing_solver_calls": 6550,
  "proven_optimal_batches": 6515,
  "infeasible_batches": 0,
  "infeasible_scenarios": 0,
  "timeout_by_runtime_rule_batches": 33,
  "timeout_by_runtime_rule_scenarios": 16,
  "termination_reason_unknown_batches": 2,
  "termination_reason_unknown_scenarios": 2,
  "nonoptimal_feasible_batches": 21,
  "nonoptimal_feasible_scenarios": 12,
  "unknown_without_incumbent_batches": 14,
  "unknown_without_incumbent_scenarios": 5,
  "model_invalid_batches": 0,
  "model_invalid_scenarios": 0,
  "slack_used_batches": 0,
  "slack_used_scenarios": 0,
  "continuous_violation_batches": 0,
  "continuous_violation_scenarios": 0
}

Timeout flags use recorded runtime at the frozen limit; exact termination cause was not saved. OPTIMAL, FEASIBLE, UNKNOWN and INFEASIBLE remain separate.

## Missing full-trial metrics

| scenario | trial | seed | method | complete | feasible_fraction | solver_runtime |
|---|---|---|---|---|---|---|
| t01_ar0.05_l0.285_j25_age_balanced_n1000_All | 1 | 1525640088 | All | False | 0.8 | 830.169 |
| t09_ar0.15_l0.285_j25_age_balanced_n1000_All | 9 | 823008364 | All | False | 0.538462 | 3449.74 |
| t10_ar0.05_l0.285_j25_age_balanced_n1000_All | 10 | 632214293 | All | False | 0.2 | 1241.31 |
| t12_ar0.15_l0.285_j25_age_balanced_n1000_Only-Cost | 12 | 1736143022 | Only Cost | False | 0.846154 | 2560.35 |
| t13_ar0.05_l0.0114_j25_age_balanced_n1000_Only-Cost | 13 | 1970528507 | Only Cost | False | 0.75 | 961.338 |

Replay evidence, per-batch statuses, pairing fingerprints and capacity workloads are in audit/. Expected and realised metrics remain distinct. Positive slack and integer-rounding discrepancies remain in solver_inventory.csv.

This is one included submission phase, not completion of the original full study.
