# Deadline-driven submission-scope amendment

Recorded on **2026-10-01 UTC**, following the user's explicit five-day submission
deadline instruction. State observation: **2026-10-01T22:36:09Z**. This is a
post-main-evaluation scope amendment, not a claim of original preregistration.

## Reason and decision made before Pareto evaluation

The originally planned full Pareto sweep has **9,750 trial-policy evaluations**.
Extrapolating the observed solver time of the completed all-routing-constraint
ablation gives approximately **34 days** on the existing four workers. This is
incompatible with the five-day submission deadline.

**The entire Pareto experiment class is excluded from this submission solely
because of computational feasibility and the deadline, not its outcomes.** At
the state observation above there were zero Pareto trial records, no Pareto raw
directory, and no Pareto stage log. Pareto results had not been observed. No
reduced grid, selected configurations, replacement seeds, or favourable subset
will be run or reported as the predefined Pareto experiment.

The full grid remains unchanged in `configs/manuscript.yaml` for future/revision
work. This amendment changes submission scope and operational scheduling only;
it does not change any experimental definition or numerical setting.

## State at amendment

| Component | Accounted / planned | Status |
|---|---:|---|
| Trained model scenarios | 225 / 225 | Previously verified and frozen |
| Main trial-policy evaluations | 1,200 / 1,200 | Sealed; no failed records |
| Ablation trial-policy evaluations | 750 / 750 | 745 complete, five failed records retained |
| Group sensitivity | 388 / 600 | Active; incomplete |
| Capacity sensitivity | 0 / 600 | Not started |
| Pareto | 0 / 9,750 | Not started; excluded from submission |
| Dedicated scalability | 0 / 500 | Not started; conditional as below |
| EO reliability | 10,216 eligible; 264 excluded | Accepted sealed analysis |
| Calibration | Available retained metrics | Overall whole-test ECE unavailable |

The last completed development suite had 104 passes, zero failures and zero
skips. It is not a final submission test certificate. Existing main and EO
findings have been observed; this amendment does not conceal that timing.

Main manifest SHA256:
`0836fe30f18d1e1731dc00c306cca4523c11fe9ed0652f049bab7845090c2d34`.

EO/prediction-validation manifest SHA256:
`1749a27084459b2a289cb0dd6ba22fbeb73d5612eb7dd7621f8a05d19cebd12e`.

Frozen configuration file SHA256:
`eb64872dc8d1f2f23eaeae6b5a409d5c1ac6ea44b2e01bc42668aec534ad27e8`.

Unmodified manuscript SHA256 at amendment:
`474066e4ced49287e726289c74e8b1cbc2c941ad0bf65b02d8c6865e4254c26f`.

## Included evidence and ordering

1. Preserve the main, EO and calibration seals, all model artifacts, seeds,
   raw observations, source/configuration hashes and all ablation failures.
2. Finish all 600 group-sensitivity evaluations unchanged, then seal and audit
   their exact planned identities and report available metric counts.
3. Finish all 600 capacity-sensitivity evaluations unchanged, then seal and
   audit them, including workload/utilisation and all failures.
4. Prevent the original controller from entering the Pareto computation after
   capacity sensitivity. A separate operational hold must not interrupt a
   running group/capacity evaluation or change the Pareto definition.
5. Decide dedicated scalability using only completion time and remaining
   deadline budget, never its outcomes. Its frozen 500 single-batch solves have
   a nominal 300-second-per-solve budget of 10.42 worker-parallel hours, before
   loading/prediction/serialization overhead. Allow up to one day. Run the
   unchanged full grid only if at least 72 hours remain at launch, reserving
   24 hours for this stage and at least 48 hours for validation/packaging.
   This is a launch/scope criterion, not a new solver timeout. Otherwise omit
   the entire class. Any partial outputs must be preserved but cannot become
   a selectively reported scalability table.
6. Create `submission_evidence_manifest.json` only after included classes have
   all planned outcomes accounted for, integrity checks pass, and submission
   artifacts/audits exist. This does **not** certify completion of the original
   13,400-evaluation full study. Preserve its original denominator separately.

The exact deadline and venue requirements have been requested. Until confirmed,
the scheduling budget is provisionally five days from the request (approximately
2026-10-06T22:35Z); any clarification is recorded separately, not silently used
to rewrite this amendment or select results.

## Statistical and manuscript consequences

- Include all completed main operating conditions and both frozen FairDefer EO
  tolerances, 0.02 and 0.05, across the six regimes. Call this an **operating-point
  trade-off**, not a Pareto analysis/frontier or comprehensive parameter sweep.
- Preserve all five ablation failures and any subsequent failures. A missing
  required batch makes full-trial metrics unavailable. Report available n and
  planned n=25; never impute results or present unequal coverage as identical.
- Retain OPTIMAL, FEASIBLE, UNKNOWN without incumbent and INFEASIBLE separately.
  An UNKNOWN outcome is not proven infeasibility. No outcome-driven retries.
- Keep the predefined two-sided Student-t 95% CI formula. Its uncertainty is
  across model/simulation trials on a fixed BAF dataset, not dataset resampling.
- Separate realised EO differences against baselines from batchwise expected-EO
  reliability. Preserve the accepted weak/negative correlations and classify
  the existing "closely tracks" claim as contradicted. Do not filter/recalibrate.
- Do not invent overall whole-test ECE. Use recoverable frozen calibration only.
- Remove the unsupported Pareto claim/figure in the submission manuscript after
  evidence sealing and claim audit. If scalability is omitted, remove its old
  table and report only measured solver behaviour at evaluated configurations.
- Audit every retained empirical claim against included sealed evidence, using
  `results/baf_corrected/audit/submission_claim_audit.md`. No empirical manuscript
  replacement is authorized before the submission evidence and audit gate.
- Retain the test-label-parsing versus fitting/selection exclusion distinction,
  simulation limitations, integer-rounding effects and solver limitations.

No experimental class is omitted because it produced an unfavourable finding.
Omitted Pareto work is unexecuted work, not a scientifically failed experiment.
The submission gate is separate from, and must not falsely satisfy, the original
full-study publication gate.
