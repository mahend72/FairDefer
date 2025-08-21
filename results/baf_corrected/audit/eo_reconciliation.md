# EO evidence reconciliation (not full-study completion)



## A. Mean realised EO relative to a baseline



The following are the sealed paired main-stage contrasts against DeCCaF. Negative differences mean lower realised EO. These descriptive differences do not establish batchwise proxy reliability or statistical significance.

| alert_rate | lambda | method | complete_pairs | delta_eo_difference_mean | delta_eo_difference_ci95_half |
|---|---|---|---|---|---|
| 0.05 | 0.0114 | FairDefer-0.02 | 25 | -3.19298e-05 | 0.00151201 |
| 0.05 | 0.0114 | FairDefer-0.05 | 25 | 0.000200012 | 0.001467 |
| 0.05 | 0.057 | FairDefer-0.02 | 25 | -0.00699281 | 0.00420925 |
| 0.05 | 0.057 | FairDefer-0.05 | 25 | -0.00343413 | 0.00333538 |
| 0.05 | 0.285 | FairDefer-0.02 | 25 | -0.0217114 | 0.0115046 |
| 0.05 | 0.285 | FairDefer-0.05 | 25 | -0.00970859 | 0.00762923 |
| 0.15 | 0.0114 | FairDefer-0.02 | 25 | -0.00546274 | 0.00180231 |
| 0.15 | 0.0114 | FairDefer-0.05 | 25 | -0.00450403 | 0.00204906 |
| 0.15 | 0.057 | FairDefer-0.02 | 25 | -0.013279 | 0.00710173 |
| 0.15 | 0.057 | FairDefer-0.05 | 25 | -0.00189581 | 0.00342109 |
| 0.15 | 0.285 | FairDefer-0.02 | 25 | -0.0416628 | 0.0121081 |
| 0.15 | 0.285 | FairDefer-0.05 | 25 | -0.023495 | 0.0081662 |



## B. Expected versus realised EO within batches



This is a different empirical question. Every predefined method/regime stratum, including undefined correlations, is retained below; no pooled correlation is added.

| experiment | alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | n | pearson | spearman | total_batches | excluded_batches | exclusion_reasons | correlation_status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 104 | 0.23385 | 0.186081 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | FR | 104 | NA | NA | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | insufficient batches or constant input |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | 104 | 0.0907542 | 0.130086 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | 104 | 0.0671516 | 0.103997 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | OC | 104 | NA | NA | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | insufficient batches or constant input |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | OvA | 104 | 0.221798 | 0.0984763 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | Random | 104 | 0.186854 | 0.146805 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | WorkerRates | 104 | 0.242179 | 0.245823 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 111 | 0.0742503 | 0.0922429 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | FR | 111 | NA | NA | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | insufficient batches or constant input |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | 111 | -0.0807451 | 0.0562654 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 111 | 0.0121808 | 0.177439 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | OC | 111 | 0.547121 | 0.194538 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | OvA | 111 | -0.0621583 | -0.0797562 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | Random | 111 | 0.098038 | 0.0942875 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | WorkerRates | 111 | 0.0664325 | 0.025509 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 117 | 0.203178 | 0.120855 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | FR | 117 | NA | NA | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | insufficient batches or constant input |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | 117 | -0.0561223 | -0.18921 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | 117 | 0.0262088 | -0.015252 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | OC | 117 | 0.462658 | 0.484722 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | OvA | 117 | 0.303904 | 0.235123 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | Random | 117 | 0.0845188 | 0.118697 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | WorkerRates | 117 | 0.165202 | 0.188306 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 307 | 0.026893 | 0.0170067 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | FR | 307 | NA | NA | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | insufficient batches or constant input |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | 307 | 0.0113107 | 0.0278492 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | 307 | 0.0231649 | 0.0181607 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | OC | 307 | 0.139499 | 0.146337 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | OvA | 307 | 0.0718545 | 0.0284569 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | Random | 307 | 0.161969 | 0.144983 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | WorkerRates | 307 | 0.033872 | 0.0389637 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 315 | -0.0129699 | -0.00565206 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | FR | 315 | NA | NA | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | insufficient batches or constant input |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | 315 | -0.154372 | -0.0366167 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 315 | -0.0351845 | -0.031545 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | OC | 315 | 0.150747 | 0.146807 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | OvA | 315 | -0.0172906 | -0.00387656 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | Random | 315 | 0.0830637 | 0.0961124 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | WorkerRates | 315 | 0.146566 | 0.103584 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 323 | 0.217224 | 0.219925 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | FR | 323 | NA | NA | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | insufficient batches or constant input |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | 323 | -0.0414638 | -0.0383784 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | 323 | 0.0434691 | 0.0500678 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | OC | 323 | 0.485604 | 0.440148 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | OvA | 323 | 0.192371 | 0.193767 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | Random | 323 | 0.0737675 | -0.010524 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | WorkerRates | 323 | 0.253784 | 0.262169 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |



## Unchanged definitions and population



Expected positive mass is sum(p_hat) within group; expected TPR is sum(p_hat * (1 - selected_worker_FN_probability)) / max(sum(p_hat), delta). Eligibility requires group mass >= m. Expected EO is max minus min expected TPR over eligible groups. Realised TPR uses the saved final decisions among actual positives in those same eligible groups; realised EO is their max-minus-min gap.

Frozen delta=1.0; m=5.0. Total batch records=10480; eligible=10216; excluded=264. Exclusion reasons: {"fewer than two expected-mass-eligible groups": 264}.

The complete batch identities, inclusion flags, exclusion reasons, sample counts and both gaps were compared against the earlier sealed main-stage eligibility audit. No added/dropped batch, changed eligibility or changed metric was allowed. This is artifact-based evidence, not an operating-system proof of every action.

Scatter source: prediction_validation/eo_batches.csv. Group masses/positive counts: prediction_validation/eo_group_counts_mass.csv. Figure: prediction_validation/eo_reliability.pdf. Analysis strata are the frozen reporting KEYS; no correlation CI or significance test was added.



## Claim reconciliation



| Manuscript claim | Existing value | Generated BAF value | Difference | Supported? | Source artifact |
|---|---|---|---|---|---|
| expected EO closely tracks realised EO | closely tracks; see the original all-batches correlation table | All 12 predefined FairDefer method/regime strata: Pearson -0.154372 to 0.0907542; Spearman -0.18921 to 0.177439. All-method analysis retains 10216 eligible records and 264 predefined exclusions. No pooled coefficient was computed. | Weak/negative batchwise proxy reliability is distinct from average realised EO reductions versus baselines. The original pooled numbers do not define a matching predefined estimand; no numerical pooled difference is invented. | CONTRADICTED: accepted sealed EO analysis; descriptive evidence, not a significance test | results/baf_corrected/audit/prediction_validation/eo_correlations.csv |

The final qualitative claim status is CONTRADICTED. This must not be downgraded merely because comparison A shows average realised-EO reductions. Existing manuscript coefficients remain untouched until the full-study gate; no comparable pooled replacement coefficient is available under the predefined analysis.



## Calibration limitation



Overall whole-test ECE: **Not available from retained frozen outputs**. Available group metrics and overall alerted metrics are retained; whole-test Brier is reconstructible by sample weighting. Group ECEs are not averaged. No test rescoring, recalibration or experiment rerun is performed.



## Seals



Accepted EO/calibration manifest SHA256: `1749a27084459b2a289cb0dd6ba22fbeb73d5612eb7dd7621f8a05d19cebd12e`. Main manifest SHA256: `0836fe30f18d1e1731dc00c306cca4523c11fe9ed0652f049bab7845090c2d34`.

This document does not authorize manuscript edits, does not seal an incomplete full study, and does not change the frozen experimental sequence.
