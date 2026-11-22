# Conditional-on-label bootstrap, group-bias localisation and aggregated reliability (reviewer 6397)

**Status: NEW follow-up analysis**, built on the saved sealed assignments. It does no retraining, rerouting or CP-SAT. The original 500-replicate outputs in the parent folder are unchanged; the first-run `full` and `decision_only` results are reproduced exactly here (max difference 1e-16 over 178 stratum-metric values per variant), and the 79 undefined full-model replicates match.

Run: 500 deterministic replicates, 1200 scenarios, 10,216 eligible batches, base seed 20261122, 2 workers. Seeds, hashes and failure accounting are in `eo_conditional_provenance.json`: 0 failed scenarios, 264 batches excluded for "fewer than two eligible groups" (same as the published audit), and 0 undefined replicates in either decision-conditional variant. 11 numerical checks pass (`numerical_checks.csv`).

## Variants (assignments, groups, labels' group membership and expected EO fixed in all of them)

| Variant | What is resampled |
|---|---|
| `full` (original) | labels ~ Bernoulli(p_hat), then decision given label |
| `decision_independent` (original `decision_only`) | decision given the **observed** label; independent stream per policy |
| `decision_paired` (new) | decision given the observed label; common random numbers keyed by (case_id, worker, replicate), so a case handled by the same worker has the same simulated outcome in every policy and trial |

Pairing is justified by the data: policies within a trial share the same cases and labels, about 96% of cases get the same worker in DeCCaF and FairDefer, and about 88% of cases recur across trials.

## Task 1: conditional-on-label bootstrap

**Label uncertainty versus decision uncertainty.**
- The mean within-batch sampling SD of realised EO is 10–21% lower once labels are fixed (FairDefer/DeCCaF), i.e. 19–37% less variance (mean share attributable to label sampling about 28%). Worker-decision noise is therefore the larger part, about 63–81% of the variance. This is approximate: it compares squared mean SDs, not per-batch variances.
- The full model also gives wider bands partly because p_hat understates the positives actually present. Observed positives exceed expected positive mass by 22–28% in group 0 and 32–36% in group 1 (`mass_ratio_positives_over_mass`, pooled over eligible batches). The full model therefore draws fewer positives than occurred.
- Pairing leaves within-batch SDs unchanged (ratio 0.99–1.01), as it should. It matters for contrasts between policies: the sampling SD of the FairDefer − DeCCaF mean realised-EO difference falls from 0.0015–0.0067 (independent) to 0.0007–0.0035 (paired). All 12 observed contrasts lie inside the paired band, with no band exceeded under any variant (`paired_policy_contrast.csv`).

**Correlation and dispersion for FairDefer (12 strata).**

| Regime (alert, λ) | Policy | Obs. Pearson | Full-model 95% band | Conditional (paired) 95% band | Obs. SD realised EO | Cond. SD band | Signed bias obs (cond. band) |
|---|---|---|---|---|---|---|---|
| 0.05, 0.0114 | FD-0.02 | +0.091 | [-0.13, 0.34] | [-0.10, 0.36] | 0.0159 | [0.0088, 0.0183] | -0.0076 ([-0.0045, +0.0017]) ⚠ |
| 0.05, 0.0114 | FD-0.05 | +0.067 | [-0.15, 0.37] | [-0.10, 0.36] | 0.0162 | [0.0089, 0.0181] | -0.0078 ([-0.0044, +0.0018]) ⚠ |
| 0.05, 0.057 | FD-0.02 | -0.081 | [-0.27, 0.08] | [-0.29, 0.09] | 0.0450 | [0.0314, 0.0524] | -0.0089 ([-0.0202, +0.0050]) |
| 0.05, 0.057 | FD-0.05 | +0.012 | [-0.21, 0.17] | [-0.16, 0.20] | 0.0449 | [0.0322, 0.0533] | -0.0090 ([-0.0200, +0.0050]) |
| 0.05, 0.285 | FD-0.02 | -0.056 | [-0.18, 0.15] | [-0.12, 0.19] | 0.0628 | [0.0441, 0.0664] | -0.0153 ([-0.0263, +0.0041]) |
| 0.05, 0.285 | FD-0.05 | +0.026 | [-0.09, 0.28] | [-0.03, 0.30] | 0.0633 | [0.0463, 0.0685] | -0.0144 ([-0.0271, +0.0035]) |
| 0.15, 0.0114 | FD-0.02 | +0.011 | [-0.08, 0.13] | [-0.06, 0.13] | 0.0292 | [0.0251, 0.0344] | -0.0068 ([-0.0064, +0.0048]) ⚠ |
| 0.15, 0.0114 | FD-0.05 | +0.023 | [-0.08, 0.14] | [-0.06, 0.14] | 0.0300 | [0.0251, 0.0343] | -0.0074 ([-0.0063, +0.0049]) ⚠ |
| 0.15, 0.057 | FD-0.02 | -0.154 | [-0.10, 0.11] ⚠ | [-0.11, 0.10] ⚠ | 0.0506 | [0.0459, 0.0565] | -0.0019 ([-0.0116, +0.0100]) |
| 0.15, 0.057 | FD-0.05 | -0.035 | [-0.05, 0.18] | [-0.04, 0.18] | 0.0525 | [0.0475, 0.0581] | -0.0027 ([-0.0104, +0.0099]) |
| 0.15, 0.285 | FD-0.02 | -0.041 | [-0.10, 0.11] | [-0.07, 0.13] | 0.0605 | [0.0557, 0.0676] | -0.0138 ([-0.0180, +0.0052]) |
| 0.15, 0.285 | FD-0.05 | +0.043 | [-0.07, 0.15] | [-0.03, 0.17] | 0.0662 | [0.0590, 0.0707] | -0.0140 ([-0.0167, +0.0068]) |

⚠ = observed value outside the 95% band. Conditioning on labels leaves the Pearson conclusions unchanged: the observed value is inside the band in 11 of 12 strata (full: 11; independent decisions: 10; paired decisions: 11). The one exception in every variant is FD-0.02 at alert 0.15, λ=0.057 (−0.154 against [−0.11, 0.10]). FD-0.05 at that regime is also outside under independent decisions only. Dispersion: 5 of 12 FairDefer SDs were outside the full-model band, and 0 of 12 are outside either conditional band. The lower-than-simulated dispersion in the original analysis was therefore mostly label-model noise, not a separate finding.

The last column is a different quantity from the dispersion and correlation columns: the mean over batches of (observed − expected signed TPR difference). It is discussed under Task 2.

## Task 2: group-specific bias in the signed TPR difference

The signed difference is group 0 minus group 1. For every group, policy and regime, the gap between realised TPR and the published expected TPR is split into two parts (`group_bias_by_regime_group_policy.csv`, `signed_bias_decomposition.csv`):
- **Label effect:** surrogate-expected TPR on the *observed* positives minus the published p_hat-weighted expected TPR. This reflects p_hat (who actually turns out positive), not the worker model.
- **Decision effect:** realised TPR minus the surrogate-expected TPR on the observed positives. This reflects the FN estimates.

**What the data show (DeCCaF and FairDefer-0.02/0.05; 18 policy × regime rows).**
- The signed gap (observed − published expected) is negative in all 18 rows, between −0.0035 and −0.0187.
- **Label effect** on the signed gap: negative in every row (−0.0004 to −0.0135) and distinguishable from zero in 12 of 18 (trial-level 95% CI). Averaged over the 18 rows it accounts for about 44% of the signed gap, but the share depends strongly on regime: 6–22% at λ=0.0114, 20–56% at alert 0.15, λ=0.057, 32–38% at alert 0.15, λ=0.285, 43–47% at alert 0.05, λ=0.057 and 67–75% at alert 0.05, λ=0.285.
- **Decision effect** on the signed gap: negative in every row (−0.0015 to −0.0124), but its trial-level CI excludes zero in only 3 of 18 rows: the three policies at alert 0.05, λ=0.0114. This is where the label share is smallest, so the remaining discrepancy there is mostly a decision effect.
- **By group:** realised TPR is above the surrogate's prediction for the observed positives in most rows for both groups, which means the workers do slightly better than the FN estimates imply. For group 1 this holds in 17 of 18 rows (+0.0006 to +0.0150, CI excludes zero in 12). For group 0 it holds in 15 of 18 (−0.0044 to +0.0080, CI excludes zero in 3). Group 1's advantage is larger, so group 0 minus group 1 is negative. The three negative group-0 rows are alert 0.05, λ=0.0114.
- **Human-routed positives:** the observed miss rate is below the estimated FN in 17 of 18 rows for group 1 (excess −0.031 to +0.002) and in 15 of 18 for group 0. Mean per-trial z-scores lie between −0.9 and +0.9, so none is significant at the per-trial level.
- Machine-routed positives contribute no decision noise: their FN estimate is 0 (the saved Bernoulli variance of machine decisions is exactly zero, checked over all 20,960 group-batches).
- The pooled z-scores in `group_bias_by_regime_group_policy.csv` treat 25 trials as independent. They are inflated by roughly 5× because trials share about 88% of their cases, so they should not be used for inference.

**Persistence after accounting for finite positive counts.** After conditioning on the labels and the workers' noise, the FairDefer observed signed bias minus the conditional-bootstrap mean is −0.0006 to −0.0086 (mean −0.0045), against −0.0016 to −0.0155 (mean −0.0089) in the full-model comparison. About half of the earlier discrepancy was therefore a label-composition effect. The remainder is small but has a consistent sign (12 of 12 FairDefer strata) and falls outside the conditional band in 4 of 12: both FairDefer settings at λ=0.0114, for each alert rate. Not significant in the other 8.

**Concentration.** The residual is largest at λ=0.0114 (4 of 4 FairDefer strata outside the band, about −0.006) and at alert 0.15, λ=0.285 (about −0.008, but inside the wide band). It is smallest at alert 0.15, λ=0.057 (−0.0006 to −0.0022).

**What we do and do not conclude.**
- Supported: p_hat underestimates positives at the alerted set by about 22–36%, and positives are distributed across groups differently from the p_hat-weighted expectation. This explains about 44% of the signed discrepancy overall, and little (6–22%) at λ=0.0114.
- Weakly supported, not established: human decisions are slightly better than the FN estimates imply, more for group 1 than group 0. The effect is small, and its significance depends on how much information the 25 trials carry; they share most cases.
- Not claimed: that the surrogate is misspecified in a way that matters for FairDefer's routing. We have not tested that, and a small, consistent offset is also what mild calibration drift would produce.

## Task 3: aggregated reliability

**Signed TPR difference aggregated within each trial (batch means; n = 25 trials per policy and regime, not pooled across policies).** Observed Pearson correlation between expected and realised signed means versus the bootstrap (`conditional_vs_original_bootstrap.csv`, level `trial_mean`):
- FairDefer, 12 strata: outside the band in 3 (full), 4 (independent decisions) and 5 (paired decisions). The consistent ones are alert 0.15, λ=0.057 (−0.42 and −0.09 observed against bootstrap means of 0.12 and 0.45) and alert 0.15, λ=0.285 for FD-0.02 (−0.30 against 0.12).
- So aggregating the signed difference does **not** recover the agreement the surrogate-correct simulation predicts in these regimes. At the other regimes, observed values are low but inside wide bands.
- The mean realised signed difference per trial is below the surrogate's prediction in 12 of 12 strata, as in Task 2.
- Trial-level SD of the realised signed difference is inside the band in 12 of 12 under both conditional variants (11 of 12 under the full model).
- For absolute EO at the trial level, FairDefer is outside in 2 of 12 under all three variants (FD-0.02 and FD-0.05, alert 0.15, λ=0.057, below the band).
- Trials reuse about 88% of cases, so these 25 points are not independent. The bootstrap bands treat the trials' simulated draws as shared where cases and workers coincide (paired variant) and independent otherwise. They are conditional simulation bands, not uncertainty over new datasets.

**Why "39 of 41" earlier and what it means for FairDefer.** The 41 strata are every policy-by-regime cell with a defined batch-level Pearson correlation: 8 policies × 6 regimes = 48, minus FR (always zero EO, correlation undefined) and OC at alert 0.05, λ=0.0114 (undefined), giving 41. Of these, 12 are FairDefer (2 settings × 6 regimes), 6 are DeCCaF and 23 are other baselines (`strata_accounting.csv`). Under the full model, 2 of the 41 were outside the band, and one of those two is a FairDefer stratum; so FairDefer had **11 of 12 inside**. Under the conditional variants:

| Variant | All 41: outside | FairDefer (12): outside | DeCCaF (6): outside | Other baselines (23): outside |
|---|---|---|---|---|
| full | 2 | 1 | 0 | 1 |
| decision, independent | 9 | 2 | 1 | 6 |
| decision, paired | 8 | 1 | 1 | 6 |

The number outside is higher conditionally, almost entirely for the baselines, chiefly OC (all 5 of its defined strata are outside). Baselines have far wider spreads of expected EO, so the bands are tighter in correlation units and small departures show up. The 39/41 figure is therefore not specific evidence about FairDefer, and the conditional analysis does not change the FairDefer count by more than one stratum.

## Does the original finding stand?

**Supported.**
- Weak batch-level correlation for FairDefer is what finite samples alone would produce. This holds whether labels are sampled (11 of 12 inside) or held fixed (10 or 11 of 12 inside). Both noise sources are large relative to the narrow range F0 allows.
- The observed realised-EO dispersion is within the conditional bands in all 12 FairDefer strata.
- The observed FairDefer − DeCCaF differences in mean realised EO are within the paired bands in all 12 strata, so they are what the surrogate predicts given the assignments.

**Contradicted or unresolved.**
- Alert 0.15, λ=0.057: batch- and trial-level correlations fall below the bootstrap range for several policies (FD-0.02 in every variant, DeCCaF and FD-0.05 at the trial level).
- The aggregated signed expected-versus-realised relationship is weaker than simulated in 3–5 of 12 FairDefer strata.
- A small, consistent negative offset in the signed TPR difference remains after conditioning (mean −0.0045, outside the band in 4 of 12).
- p_hat understates the positives by 22–36%, which the full-model null assumed away.

## Limitations to acknowledge

1. Conditional simulation on fixed BAF cases, assignments and surrogate. No uncertainty over new datasets is claimed.
2. Cases are reused across trials (about 88% overlap), so trial-level statistics and pooled z-scores overstate information. Paired variants share outcomes where case and worker coincide, but the 25 trials are still not independent draws.
3. About 250 stratum-metric comparisons per variant, with no multiplicity adjustment. Isolated exceedances are expected by chance; the repeated alert-0.15, λ=0.057 pattern is not isolated.
4. `p_hat`, FN and FP are treated as exact in the null. The conditional variants avoid the label model but still assume the worker FN estimates are right, so they cannot test those.
5. Label-versus-decision shares are approximate (squared mean SDs).
6. Repository tests after adding the new ones: 145 passed, 1 failed (looks for `Fairdefer-manuscript.tex`, the repo has `AAMAS-manuscript.tex`; unrelated to this work), 1 skipped. The 6 new tests are in `tests/test_eo_conditional.py`.

## Draft rebuttal paragraph for reviewer 6397

> To test whether finite samples alone can explain the weak batch-level association between expected and realised EO, we ran two simulations that hold every assignment fixed (500 replicates; 1200 scenarios; 10,216 eligible batches). The first resamples labels from the fitted risk model and then worker decisions; the second keeps the observed held-out labels and resamples only the routed workers' decisions, with paired draws so that the same case–worker pair has the same outcome across policies. A single batch's realised EO gap has a sampling SD of about 0.01–0.07, while FairDefer's expected EO varies by only about 0.001–0.016 because F0 constrains it. For FairDefer the observed Pearson correlation lies within the simulated 95% range in 11 of 12 regime–setting strata when labels are sampled and in 10–11 of 12 when labels are held fixed, and the observed realised-EO dispersion lies within the conditional range in all 12. About 28% of the sampling variance comes from which cases are positive, the rest from worker decisions. We therefore agree that weak batch-level correlation by itself does not show that the surrogate is unreliable, and we will qualify the claim. The simulation does not establish that the surrogate is correct. Alert rate 0.15 with λ=0.057 shows correlations below the simulated range, the aggregated signed TPR difference agrees with the simulation less well than absolute EO does, and the realised signed difference sits consistently about 0.005 below the surrogate's prediction after conditioning on labels. Part of the original offset reflects `p_hat` understating positives by 22–36% at the alerted set. These simulations are conditional on the fixed BAF cases, assignments and fitted model, and cases are reused across trials, so they do not quantify uncertainty over new datasets.
