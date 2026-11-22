# Calibration audit of the alerted population and its implications for FairDefer's expected EO (F0)

**Status: NEW analysis, not a sealed or published result.** It reads the sealed, frozen assignments only (`p_hat`, `estimated_fn`, month-7 labels). Nothing was retrained or recalibrated, and no routing or CP-SAT was run. Script: `scripts/eo_calibration_audit.py`. Provenance and hashes: `calibration_audit_provenance.json`. Run settings: 1000 case-cluster bootstrap draws, 5000 shared-case reference simulations, 200 EO reference replicates, base seed 20261122. Tests: `tests/test_eo_calibration_audit.py`.

Labels: **[V]** verified from saved data. **[P]** possible explanation, not tested.

## Data and checks
- 1200 main-stage scenarios (grouping age, balanced capacity, 6 regimes of alert rate × λ, 25 trials, 8 methods). Every `assignments.parquet` hash matches the sealed manifest. `numerical_checks.csv` has 16 checks, all passing. They include:
  - the saved alerted-set ECE and Brier are reproduced to 1e-16 on 300 trial×group rows;
  - positive counts and expected mass match `eo_positive_counts.csv`;
  - F0 expected TPR matches the saved values to 3e-15;
  - the observed batch Pearson correlations match the earlier bootstrap table;
  - the alerted case table is identical across all 8 methods within a trial.
- Trials are not independent datasets. About 94–95% of alerted instances are repeats of a case already alerted in another trial of the same regime. Every inference below is therefore made at the case level (case-cluster bootstrap, and a reference simulation with one Bernoulli label per unique case shared by all trials). Per-trial z-scores are reported but flagged "naive" in the CSVs.
- Whole-test predictions were not retained, so only the saved group-level whole-test ECE/Brier are available. The whole-test mean predicted risk, the whole-test signed bias and the whole-test calibration slope cannot be computed. No whole-test claim below goes beyond those saved numbers.

## Task 1: alerted-case calibration
- **Underprediction is large and universal in the alerted set.** Per regime and group, trial-mean observed/expected positives are 1.22–1.28 (group 0) and 1.32–1.37 (group 1), 1.26–1.31 over both groups. This reproduces the earlier 22–36%. All 300 trial×group cells exceed 1 (range 1.10–1.54), and the case-cluster 95% CI excludes 1 in all 18 regime-group rows (lowest lower bound 1.12). It is not specific to alert rate: the mean per-trial ratio is 1.30 at alert 0.05 and 1.30 at 0.15 (`positive_mass_audit.csv`).
- **Relative versus absolute.** The absolute gap (prevalence minus mean predicted risk) is 1.5–5.5 percentage points (case-cluster CIs in the CSV). It is larger at alert 0.05, where the alerted cases are higher-risk, and larger for group 1. Brier is 0.108 on average. The 10-bin reliability term is 0.002, about 2% of Brier. In relative terms the counts are off by ~30%, but in absolute terms the error is small next to the irreducible outcome noise. Brier skill against a constant predictor at the alerted prevalence is only 0.08.
- **Alerted ECE exceeds whole-test ECE** (0.017–0.060 vs 0.002–0.009 by group). The two are not directly comparable, because alerted cases have a much higher base rate than the whole test set (month-7 prevalence 1.47%). A whole-test ECE of 0.003–0.009 is itself a large fraction of a 1.5% base rate, so the saved whole-test ECE cannot rule out a relative error of this size in the whole population. Whole-test Brier (0.011–0.027) is not comparable to alerted Brier (0.06–0.15) for the same reason.
- **Risk bins** (`calibration_by_risk_bin.csv`; label-free quantile bins of `p_hat`, pooled over trials, all 72 bins have adequate size):
  - Bins 0–4 (the lower ~95% of predicted risk) have pooled ratios of 1.11–1.63, and the cluster CI lower bound exceeds 1 in 48 of 60 bin-regime-group cells.
  - The top bin (top 5%, p roughly 0.33–0.85) has ratios 0.88–1.16, with CI including 1 in 11 of 12 regime-groups.
  - So underprediction is risk-dependent: it is concentrated at low and mid predicted risk and absent at the top. Within each bin the ratio is similar across alert rates and λ.
- **Logistic recalibration diagnostics** (diagnostic only, never applied): trial-mean slope 0.77–1.07, calibration-in-the-large intercept 0.26–0.41 logits. Mostly an additive logit shift, with some compression at alert 0.05 and large λ.

## Task 2: statistical assessment
- Reference model: independent Bernoulli(`p_hat`). Under the shared-case reference (5000 simulations) the trial-mean O/E ratio has a 95% band of roughly 0.89–1.13 (group level) and 0.93–1.08 (both groups). The observed ratios (1.22–1.37) lie beyond the simulated maximum in every one of the 18 rows (p ≤ 4e-4, the simulation floor).
- Cluster-aware z for the trial-mean count is 4.8–6.7 per group, and 7.3–9.0 over both groups. Because trials overlap so heavily, the effective information is about one trial: the cluster SD is only 1–3% smaller than the single-trial Poisson-binomial SD. The naive per-trial z-scores give almost the same numbers, so treating trials as independent does not drive the conclusion here (it would for other statistics).
- **Reading.** Finite-sample variability under the stated reference model does not explain the count excess: the excess is 5–9 reference SDs, and about 150–233 positives over both groups per regime. This is a rejection of the reference model *as a description of these labels*. It is not by itself evidence of misspecification of the routing model: the ratio is a relative error; the absolute error is 1.5–5.5 pp; and the test does not say *why* (see below).

## Task 3: implications for F0

**Analytic and numerical fact [V].** F0's expected TPR for group g is Σp(1−fn)/max(Σp, δ). It is invariant to any multiplicative rescaling of the group's risks (checked numerically, max change 4e-15, on 652 FairDefer-0.05 group-batch cells). So a *uniform* underprediction by 30%, whether common or group-specific, cancels in F0. Only risk-*dependent* distortion matters, because it changes the relative weights of cases with different estimated FN. The eligibility rule (mass ≥ 5) and floor (δ = 1) are inactive at these masses. The bin results show the distortion is risk-dependent (≈1.3–1.4 at low/mid risk, ≈1.0 at top), so F0 is not fully insulated.

**Decomposition of the signed expected-vs-realised gap** (group 0 minus group 1 TPR; `eo_decomposition_by_regime_method.csv`). Label effect = TPR weighted by the observed labels minus F0's p-weighted TPR (what the case-risk estimates get wrong about *who* is positive). Decision effect = realised TPR minus that label-weighted TPR (what the selected workers' FN estimates get wrong given the positives).
- Averaged over the 6 regimes, per method: total bias −0.0091 (DeCCaF), −0.0090 (FairDefer-0.02), −0.0092 (FairDefer-0.05). Label effect −0.0047/−0.0045/−0.0045. Decision effect −0.0043/−0.0045/−0.0048. **About half the mean signed offset is on the case-risk side and half on the worker-FN side**, but the split varies by regime. Label effect dominates at alert 0.05 with λ ≥ 0.057 and decision effect dominates at λ = 0.0114. The trial-level intervals shown are descriptive (trials not independent).
- **Selected-worker FN** (`human_fn_audit.csv`, `human_fn_by_estimate_bin.csv`). Overall, human-routed positives miss *less* often than estimated: observed/expected misses 0.955 (DeCCaF), 0.958 and 0.955 (FairDefer), group 1 0.91 and group 0 0.98. Machine decisions are deterministic (FN ∈ {0,1}, always equal to the decision), so they contribute no discrepancy. By FN-estimate bin the pattern is not a constant offset:
  - low estimated FN (0.05–0.10): observed/expected 1.17 (FairDefer-0.05, CI 1.10–1.23);
  - mid (0.10–0.20): 0.98;
  - high (0.20–0.40): 0.90, CI 0.87–0.92.
  The same signature appears, more strongly, under Random routing (1.22 at 0.05–0.10, 1.52 at 0.02–0.05, 1.01 at 0.20–0.40), so it is not produced by optimiser selection on the estimated FN [V]. A possible reading is that the FN estimates are noisy and regress toward their mean [P, not tested].

**Shared-case reference simulations** (`eo_shared_case_reference.csv`; 18 strata = FairDefer-0.02/0.05 and DeCCaF × 6 regimes; labels Bern(`p̄_c`) shared across trials, decisions from the saved FN with common random numbers). Observed value outside the 95% band, calibrated reference:

| Statistic | Outside band | Median observed percentile |
|---|---|---|
| Batch Pearson, expected vs realised EO | 3 of 18 | 0.49 |
| Batch Spearman | 1 of 18 | 0.48 |
| Mean signed bias (total) | 3 of 18 | 0.18 |
| Label effect | 0 of 18 | 0.30 |
| Decision effect | 4 of 18 | 0.22 |
| Mean realised absolute EO | 7 of 18 | 0.19 |

The 18 strata share cases and are not independent, and no multiplicity correction is applied. In every stratum the observed signed offset is negative, and the median percentile for the offset is 0.18, so the offset is individually unremarkable but systematically one-signed.

**Stress test (not a recalibration, not a routing evaluation).** The same simulation with labels drawn from Bern(min(1, r_g p̄)), where r_g is the group's observed O/E ratio, is a what-if about the *truth*; it does not change `p_hat`, the assignments or any model, and r_g is set from test labels purely to size the stress. The correlation outcomes are essentially unchanged (Pearson outside in 3 of 18, Spearman in 3 of 18), as the scale-invariance argument predicts. The realised-EO level is closer to the observed one (outside 1 of 18 vs 7 of 18): more positives means less sampling noise in TPR.

**What we did not do.** We did not recalibrate, did not re-solve routing under any adjusted risk, and so make no claim that a calibration correction would improve routing or fairness. The label-weighted quantity is an exact accounting identity on observed labels, not a corrected model.

## Possible explanations for the underprediction [P, none verified]
1. **Temporal drift.** Saved month statistics show fraud prevalence of 0.9–1.1% in the alert months, 1.1–1.2% in the downstream months, 1.34% in validation and 1.47% in test. A rising base rate is the kind of shift that produces a mostly additive logit offset like the one seen. The saved evidence does not say which partition the calibration set came from or what its prevalence was.
2. **Selection into the alerted set.** Selecting on the score alone preserves calibration if the model is calibrated in the whole population, so selection by itself would not create this. It could matter only if the whole-test model were also off, which cannot be checked without whole-test predictions.
3. Differences between calibration data and test data beyond prevalence (covariate shift).

## Limitations
- One dataset (BAF month 7), fixed cases, one model per trial. No uncertainty over new datasets is claimed.
- The reference simulation treats `p̄_c`, the mean score over the trials that alert the case, as the true risk. This is an approximation when per-trial scores differ.
- FN-bin ratios use case-cluster bootstrap but pool regimes; cases recur across regimes.
- The group scaling in the stress test uses test labels to choose its size, so it is a diagnostic only.
- Many strata and metrics, no multiplicity adjustment.
