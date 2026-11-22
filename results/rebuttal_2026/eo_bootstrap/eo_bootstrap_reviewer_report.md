# EO finite-sample bootstrap: reviewer report (AAMAS 2027 reviewers 6397, 8hAz, Ln1K)

**Status: NEW analysis.** It reads the saved sealed assignments and does not change them. It does no routing, no training and no CP-SAT solving. Published definitions are reused unchanged: expected positive mass threshold 5, denominator floor 1, `max - min` over eligible groups.

Run settings: 500 replicates per batch and variant, 1200 scenarios (all 8 methods × 6 regimes × 25 trials), 10,216 eligible batches (264 excluded, the same as the published audit), 2 workers, base seed 20261122. Exact seeds, source hashes and input hashes are in `eo_bootstrap_provenance.json`. A 100-replicate pilot was run first and validated the implementation. Numerical checks are in `numerical_checks.csv`; all 18 pass:
- Recomputed batch EO values and group counts equal the published `eo_batches.csv` and `eo_group_counts_mass.csv` to ≤1e-14.
- Recomputed stream metrics equal `trial.csv` for all 1200 scenarios.
- The FairDefer − DeCCaF mean contrasts equal `paired_tradeoffs.csv` to ~1e-16.

## Method

Assignments are held fixed. Per case, a synthetic label is drawn as `Y ~ Bernoulli(p_hat)`, and the selected worker's decision is then drawn from its saved conditional probability: false negative given `Y=1`, false positive given `Y=0`.
- **Full model:** labels and decisions are both resampled.
- **Decision-only model (secondary):** the observed labels are kept and only worker decisions are resampled.

Group sufficient statistics (positives, true positives) are computed by one matrix product per batch. Batches where simulated realised EO is undefined (an eligible group with zero positives) are recorded, not dropped silently: 79 of 5.1M batch-replicates in the full model and 0 in decision-only (`n_batch_reps_undefined`). Correlations ignore undefined entries per replicate.

**What the bootstrap does and does not measure.** It is conditional simulation variability on the fixed BAF cases and assignments under the null "the surrogate is correct". It is not uncertainty over new datasets. Cases and batches are reused across the 25 trials, so batches pooled within a stratum are not independent. "Outside band" below is a descriptive flag, not a calibrated test. The conditional bands can be narrow, particularly for means over hundreds of batches.

## Answers

### 1. Positive counts per group in typical batches (`eo_positive_count_distribution.csv`)

Eligible-group medians:
- **Alert 0.05:** about 105–108 positives in group 0 and 67–69 in group 1.
- **Alert 0.15:** about 54–56 and 28–30.
- **Tails:** 5th percentile values go down to 9–13 (alert 0.05, λ≥0.057) and 17–19 (alert 0.15, group 1). Minima are 4–5 positives.
- **Share of batches with fewer than 30 positives in group 1:** 49–60% at alert 0.15, and 4–14% at alert 0.05.

### 2. EO variation expected from finite-sample noise alone

- **Binomial SE of one batch's EO gap** (`eo_positive_counts.csv`, mean over eligible batches): about 0.045–0.050 at alert 0.05 and 0.066–0.071 at alert 0.15 for DeCCaF/FairDefer.
  - The heterogeneous (Poisson-binomial) version, which conditions on the observed labels, is about 5–8% smaller.
  - The expected-mass version is about 15% larger.
- **Bootstrap SD of realised batch EO** (full model, mean of within-batch SDs): about 0.013 (alert 0.05, λ=0.0114) up to about 0.075 (alert 0.15, λ=0.285). These agree with the analytic SEs. The bootstrap is exact under the model.
- **Fold bias:** the gap is an absolute difference, so even a perfectly calibrated surrogate gives mean realised EO ≈ 0.8·SD of the signed difference, not the expected EO. Mean realised EO for FairDefer is 0.013–0.082 against expected EO of 0.002–0.019.
- **Restricted range of expected EO.** FairDefer enforces F0, so expected EO is squeezed against the cap:
  - FairDefer-0.02: mean expected EO is 0.0018–0.0186, within-stratum SD is 0.0014–0.0063 and the maximum is ≤0.0201. At alert 0.15, λ=0.285, SD is 0.0037 with a ceiling at the 0.02 bound.
  - FairDefer-0.05: SD is 0.0014–0.016.
  - Sampling noise in realised EO is therefore roughly 5–20× larger than the spread of the quantity being predicted. Under surrogate correctness, correlations near zero are the expected outcome for FairDefer.
- **Assumptions and limits of the approximations:**
  - The binomial formulas assume independent cases within a batch and a common hit rate.
  - The heterogeneous version relaxes the common hit rate. It still assumes independent decisions given labels.
  - The full model draws labels independently.
  - None of them captures dependence through shared experts or shared data, nor uncertainty in the estimated `p_hat`/FN/FP. Positive counts are random in the full model but fixed in decision-only.
  - TPR is a ratio, so the delta-method SE is poor when positives are below about 15.

### 3. Is the observed weak correlation consistent with that variation?

Mostly yes for FairDefer, with one notable exception.

- **Batch-level Pearson, full model (41 defined strata):** the observed value is inside the 95% bootstrap band in 39. The two outside are FairDefer-0.02 at alert 0.15, λ=0.057 (−0.154 against the band [−0.105, 0.108]) and OvA at the same regime (−0.017 against [−0.010, 0.217]). Spearman: 1 of 41 outside (WorkerRates, 0.15/0.285, 0.262 against 0.261).
- **FairDefer bootstrap means** are 0.00–0.10, matching the observed range of −0.15 to +0.09.
- **DeCCaF and baselines** have larger expected-EO spread, so the surrogate itself predicts moderate correlations (bootstrap mean up to 0.29 for DeCCaF at 0.05/0.285). The observed values there are close to it (0.20).
- **Dispersion of realised EO** is within the band in most strata, but 12 of 48 batch-level SDs fall outside. The observed SD is lower than the bootstrap in the alert-0.15 regimes (for example FairDefer-0.02 at 0.15/0.057: observed 0.0506, band [0.0524, 0.0641]).
- **Systematic offsets exist.** The observed signed TPR difference (group 0 − group 1) is more negative than the surrogate predicts in every regime (for example FairDefer-0.02, 0.15/0.285: −0.032 observed against −0.019 bootstrap). The magnitudes are about 0.005–0.016. Mean realised EO is also outside the band in 19 of 48 strata. These point to mild surrogate miscalibration. The bands here are narrow because they average over hundreds of batches.
- **Alert-0.15, λ=0.057 is a consistent exception.** Every FairDefer and DeCCaF correlation there is lower than the bootstrap, and several trial-level values fall outside the band. This regime is **not** explained by finite-sample noise under a correct surrogate.
- **Decision-only variant** (observed labels kept): Pearson is outside the band in 9 of 41 batch-level strata, against 2 of 41 in the full model. When labels are held fixed, the worker FN/FP estimates fit less well than the full model suggests.

A non-significant deviation does not show the surrogate is correct. The data cannot distinguish "correct surrogate, low power" from "mildly misspecified surrogate, low power".

### 4. Does aggregation improve the relationship?

Only in one sense (`level` column of `eo_observed_vs_bootstrap.csv`).

- **Within one policy, averaging each trial's batches** does not give a reliable relationship. FairDefer trial-mean Pearson runs from −0.51 to +0.20 with n=25, and 5 of 41 are outside the band. They are all negative-side deviations at alert 0.15, λ=0.057, except OC at 0.05/0.057, which is above the band (0.567 against 0.488).
- **Pooling across methods and trials within a regime (NEW, descriptive)** yields correlations of 0.55–0.77. The bootstrap predicts almost the same (0.54–0.73), so this is mostly between-policy variation in expected EO. One regime is outside the band (0.15/0.285: 0.774 against [0.659, 0.746]).
- **Pooling only the two FairDefer settings** gives −0.08 to +0.22, again close to the bootstrap.
- These trial points are not independent (the same cases are reused), and the pooled correlations were not predefined in the published analysis.

### 5. Is "expected EO is an unreliable batch-level predictor" adequately supported?

It should be qualified. Suggested wording is in the paragraph below.
- **Supported:** across batches, expected EO has essentially no predictive value for realised EO within FairDefer. That is also what a correct surrogate would produce, because noise dominates and F0 compresses the range.
- **Not supported:** reading the weak correlation as evidence that the surrogate is miscalibrated or misleading. The analysis does show some miscalibration (the signed-TPR offset, the narrower observed dispersion at alert 0.15, and the poorer fit when labels are held fixed). It does not show the correlation is lower than finite counts would cause, except in the alert-0.15, λ=0.057 regime.
- **Not tested:** whether expected EO predicts average realised EO across many batches or trials.

## Additional diagnostics (existing assignments only; `absolute_fairness_metrics.csv`, `absolute_fairness_trials.csv`)

Stream-level absolute EO gaps, deferral rates by group, deferral disparity and cost disparity are reported for DeCCaF and FairDefer-0.02/0.05 in every regime. Highlights:
- **Deferral disparity (`delta_def`):** FairDefer is 0.015–0.025 against DeCCaF's 0.03–0.09.
- **Stream-level EO (`stream_delta_eo`):** lower for FairDefer in 5 of 6 regimes, and equal at alert 0.05, λ=0.0114 (0.0078 for DeCCaF and FairDefer-0.02, 0.0080 for FairDefer-0.05).
- **Batch-mean absolute EO:** also close, for example 0.0124 (DeCCaF) against 0.0130 (FairDefer-0.02) at alert 0.05, λ=0.0114.
- **Cost disparity:** mixed, as the manuscript says.

Cross-checks: recomputed stream metrics equal `trial.csv` (max diff 3.6e-15), and paired contrasts equal `paired_tradeoffs.csv`. **Not done:** comparing against the rendered tables in `results/baf_corrected/submission/tables`. Those figures were not re-parsed here.

**F2 redundancy (`f2_redundancy_groups.csv`, 5240 group-batches).**
- In 5238 of 5240 group-batches (99.96%; 2 exceptions), the largest single-expert capacity (median 47) is at or below the F2 cap `floor(0.7·N_g)`. F2 therefore cannot bind through capacity alone.
- Observed top-expert load reaches the cap in 8 of 5240 group-batches (0.15%).
- This is a necessary check on existing records. It is not an ablation, since rerouting was not allowed. Whether F2 matters if capacities change is untested.

## Limitations

- Conditional on the fixed BAF cases, assignments and surrogate. No dataset-level uncertainty is claimed.
- Batches and cases are reused across trials. The bootstrap treats batches within a stratum as independent conditionally. The "outside band" flags are descriptive.
- Many comparisons were made (about 250 stratum-metric pairs per variant), unadjusted. Isolated exceedances are expected by chance.
- The final run used 500 replicates, not 1000, because 1000 would have taken hours within the 2-worker limit. Quantiles at 2.5%/97.5% from 500 draws have a Monte Carlo error of about ±0.01 in correlation units.
- `p_hat` and the FN/FP estimates are treated as exactly correct in the null. Surrogate uncertainty is not propagated.
- Existing test suite: 139 passed, 1 failed, 1 skipped. The failure (`tests/test_baf_verification.py::test_verifier_replays_shared_scenarios_and_rejects_corruption`) looks for `Fairdefer-manuscript.tex`, and the repository file is `AAMAS-manuscript.tex`. It does not touch my code and is not caused by it. I did not fix it.
- The main checkout has a stale `.git/index.lock` from a stopped `git status` (PID 673959). This work was done in a separate worktree to avoid disturbing it.

## Draft rebuttal paragraph (based only on the completed analyses)

> We thank the reviewers for pressing us on this point. We tested whether finite positive counts alone could produce the weak batch-level association between expected and realised EO, by a parametric bootstrap that keeps every assignment fixed and resamples labels and worker decisions from the fitted surrogate (500 replicates, 1200 scenarios, 10,216 eligible batches). In typical batches the smaller group has about 30 (alert rate 0.15) to 70 (0.05) actual positives, and fewer than 30 in roughly half of the alert-rate-0.15 batches. The standard error of a single batch's realised EO gap is about 0.05–0.07, against an expected-EO spread of 0.001–0.016 for FairDefer, because F0 compresses it. Under a correct surrogate we therefore expect near-zero batch-level correlations for FairDefer, and the observed values are inside the bootstrap's 95% range in 39 of 41 strata. Pooling across policies gives correlations of 0.55–0.77, which the bootstrap also reproduces. We have therefore qualified the manuscript: weak batch-level association by itself does not show that the surrogate is misspecified. The bootstrap does not support the surrogate either. Observed signed group TPR differences are consistently more negative than the model implies (by roughly 0.005–0.016), dispersion is lower than predicted in the alert-0.15 regimes, and the alert-0.15, λ=0.057 regime shows negative correlations below the simulated range. Because this simulation is conditional on the fixed BAF cases and surrogate, and cases are reused across trials, it does not quantify uncertainty over new datasets. The statement that expected EO is an unreliable batch-level predictor is supported as an empirical observation but not as evidence of surrogate miscalibration.
