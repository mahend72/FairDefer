# Current completion status

The research task is **not complete**. The framework and verification artifacts
exist, and the author has approved the corrected BAF protocol:
0–3 upstream training / 4–5 downstream training / 6 validation / 7 final test.
The real BAF study must finish before empirical claims can be certified.

## Main-stage gate reached

The main stage has completed and is sealed: **1,200/1,200 records**, with zero
failed, missing, duplicate or unexpected trial-policy records. All 150 paired
trial/regime input groups passed replay verification. The post-main suite passed
**84 tests, 0 failures, 0 skips**. These statements are sourced from
`results/baf_corrected/audit/main_results_verification.md` and its certificate.

The immutable main-manifest checksum is
`0836fe30f18d1e1731dc00c306cca4523c11fe9ed0652f049bab7845090c2d34`.
The main report and `main_manuscript_claim_audit.md` contain the generated evidence;
they do not authorize manuscript replacement. The empirical LaTeX table blocks
remain unchanged. The complete BAF verification report is still a full-study task.

The user subsequently authorized the remaining predefined phases. On
2026-09-29 UTC the main seal, every certified main audit file, frozen experimental
source and configuration were checked unchanged. The hold record was preserved
as `audit/main_stage_user_hold.released_20260929.json`, and the existing controller
was released without restarting the study. See `audit/later_stage_resume.json`.
Main outputs remain read-only. Full-study completion, sealing, tests and claim
reconciliation are still required before empirical manuscript replacement.
All following continuation counts are historical snapshots.

## Later-stage continuation checkpoint

The original controller is running the predefined ablation phase. No main
experiment was restarted. The saved-output EO/calibration audit completed into
`audit/prediction_validation/`: 10,480 batch records, 10,216 eligible EO pairs,
264 exclusions with reasons, group positive counts/masses, per-regime correlations,
group calibration and a generated scatter plot. Main raw and certified audit
hashes passed before and after derivation. No pooled correlation was introduced.
All 150 saved calibration input hashes also matched the main-stage evidence.

Overall whole-test ECE was not retained and cannot be reconstructed from group
ECEs alone. It is explicitly unavailable; group-wise ECE/Brier, overall alerted
ECE/Brier and sample-weighted overall whole-test Brier are retained separately.
No new test prediction call, fitting or recalibration was performed for this audit.

The current development suite passed **104 tests, 0 failures, 0 skips**; see
`audit/later_stage_development_tests.xml`. This is not a full post-experiment
certificate. Ablations, group/capacity sensitivity, Pareto and scalability must
finish before final reconciliation. Empirical manuscript content is unchanged.

The publication gate now additionally requires `full_study_manifest.json`, with
the complete reports, claim audit, tables and figures. No full-study seal exists
yet. It must not be fabricated for a partial study. The original controller can
continue all experiments, but cannot replace empirical manuscript content while
that gate is unmet. See `docs/later_stage_validation.md` for commands and pending
requirements. Hash-verified copies of the five extended main reporting scripts
are retained in `audit/main_reporting_source_snapshot/`; frozen experiment code
in `src/fairdefer` is unchanged.

`audit/eo_reconciliation.md` / `.json` now preserve the scientific distinction
between mean realised-EO reductions against a baseline and batchwise expected-EO
proxy reliability. All 10,480 record identities, inclusion flags, exclusion
reasons, sample counts and both EO gaps matched the earlier sealed main audit.
All 264 exclusions are for fewer than two expected-mass-eligible groups.
The final qualitative "closely tracks" claim classification is CONTRADICTED,
independently of any mean realised-EO improvement. No pooled correlation or
post-hoc closeness criterion was introduced. The original empirical manuscript
values remain unchanged pending the full-study gate.

### Recorded ablation failure

Trial 1 / nominal alert regime 0.05 / lambda 0.285 / `All` has an observed
time-limit failure in batch 3: CP-SAT returned `UNKNOWN`, with no incumbent,
after 300.014964154 seconds. This is **not** a proof of infeasibility and has
not been retried. The trial record retains `complete=False` and unavailable
full-trial metrics; four other batch assignments remain preserved.
`audit/observed_failures/t01_ar0.05_l0.285_j25_age_balanced_n1000_All.json`
records the exact seed, configuration, logs, runtime, hashes and interpretation.
The planned denominator is unchanged. The affected condition cannot have 25
complete observations even if all remaining trials succeed; a silent 24-trial
substitution is not permitted. Existing comparison/publication gates remain
closed for incomplete comparisons. The original controller continues the
remaining predefined experiments; no retry, retuning or scenario removal occurred.

At the 2026-09-30 11:38 UTC continuation check, ablations had **316/750 accounted
for: 315 completed and the same one failed record**. The original controller and
four workers remained active. Main and EO seals, the failure's four raw artifact
hashes, frozen experimental source/configuration and the manuscript hash all
passed unchanged. The 10,216 eligible EO records and 264 exclusions were verified
against the accepted artifacts again.

Audit-only changes add separate UNKNOWN-without-incumbent, INFEASIBLE and
MODEL_INVALID counts, explicit available/planned trial counts in the later-stage
report, and regression tests for n=24 versus the planned 25. Complete outcome
accounting can authorize preservation/sealing of failed evidence, not publication:
the stricter complete-metric and comparison gates are unchanged. Neither a
full-study seal nor final post-experiment certification has been produced.

## Continuation checkpoint: 2026-09-25

The existing real-study controller remains active. All **225/225 model scenarios**
have trained and passed retrospective artifact/provenance verification. The
existing global freeze gate opened and main month-7 evaluation is in progress.
This is not a completion claim for the 13,400 evaluation conditions; consult
`results/baf_corrected/logs/main.log` and `study_status.json` for newer progress.
All experiment source hashes still matched the run manifest, and all empirical
LaTeX table blocks still matched the pre-results snapshot.

The independent verifier now replays month-6 thresholds, checks shared paired
inputs and seeded capacities, and recomputes expected and realised quantities
separately. It produces `audit/BAF_verification_report.md` plus an explicit
`audit/manuscript_comparison.csv` / `.md` before manuscript replacement. The
publication gate also requires all six experiment phases, artifact checks and
the final full test run in order. Missing or failed scenarios remain visible.

The latest full development suite passed **83 tests**;
`audit/development_validation_tests.xml` records that run. This is not the required
post-experiment test result: the study controller will rerun the full suite
after the BAF artifacts and audits. Neither fixture results nor pending reports
support an empirical manuscript claim.

`audit/model_scenario_inventory.csv` records the 225 scenario identities, seeds,
fit-feature/preprocessing fingerprints, configuration/model hashes and receipt
checks. `audit/leakage_audit.json` explicitly identifies its retrospective timing.
The original lock was a cooperative fitting/evaluation guard, not an OS barrier:
the CSV loader parsed all labels for binary validity before the gate. The audited
training/selection paths exclude month 7, but a claim that its labels were never
read would be inaccurate. Per-model training durations and warning streams were
not recorded by the frozen runner and cannot be reconstructed as measured data.

After the gate, the final-evaluation split artifact revealed 96,843 month-7 cases,
including 1,428 fraud cases (1.4746%). This is descriptive only and does not change
any experiment. The full verification report remains pending until all phases
finish; no partial method results authorize manuscript replacement.

At the latest continuation checkpoint, 832/1,200 main trial-policy records had
completed, with no failed trial records logged so far.
The original controller and four evaluation workers were still active; source,
configuration and empirical table checks passed unchanged. This is a progress
snapshot, not a completed main analysis.

One audit-only `lock_evaluation_results.py --wait-for-main --post-main-tests`
process is waiting for the controller's main stage to end. Do not launch a
duplicate watcher. It will seal the exact main result set, preserving failures,
then run the full suite into `audit/main_evaluation_tests.xml`. The original
controller's experiment order is unchanged. Final reporting also seals the
full study; both write-once checksum inventories are required by the manuscript
gate. Neither a seal nor development tests alone certify empirical claims.

One separate `main_stage_report.py --wait` process waits for the existing seal
watcher and post-main test receipt. It will create the main-only verification
report, claim comparison, completeness matrix, linked provenance attestation,
paired-input replay and utility/fairness/solver/slack summaries. Later BAF phase
entrypoints now wait for that main-stage certificate, as requested; their
configuration, phase order and computations are unchanged. Audit failure is
preserved and blocks the gate. This operational gate does not authorize empirical
manuscript edits: the full-study gate remains separately required. Do not launch
duplicate watchers or restart the running evaluator.

## Implemented

The final-audit extension was validated with **67 passing tests** on 2026-09-25
while the real run continued (187/225 trained scenarios at that checkpoint).
The audit now includes orphan solver logs, explicit skipped/missing/timeout
categories, full main trial values, continuous fairness violations and slack,
calibration replay, and pre-test training receipts. No experiment source or
configuration was changed. Future manuscript replacement is followed by the
full suite again, numerical/stale-claim checks, regenerated tables/figures,
final artifact hashes and a separate scientific-integrity summary. Missing
publication assets do not prevent those scientific finalization steps.

* Strict temporal ingestion and training-only encoding; selection/calibration
  validation halves; model-fit role guards.
* LightGBM risk/alert models and Optuna, posterior odds correction, calibration.
* Feature-dependent simulated experts, single observed reviewer records,
  categorical-worker HEM-FN/FP and WorkerRates.
* Capacity-constrained CP-SAT, integer F0–F3, slack penalties, bounds/status audit,
  all six baselines and both FairDefer EO settings.
* Trial orchestration for main, ablation, group/capacity sensitivity, Pareto and
  scalability; raw assignments, seeds, solver/failure evidence and model caches.
* Metric/CI/win-rate/correlation/Pareto aggregation, generated tables and plots,
  manuscript numerical inventory, and guarded paper integration/build entry point.

## Verified

BAF Base v2 was downloaded from the official Kaggle endpoint: 1,000,000 rows,
months 0–7. Fingerprint and month counts are in `data/processed/data_audit.json`.
The corrected temporal protocol is checked before fitting. For historical audit,
the original manuscript SHA256 was
`4d65b3ab348897f62e3305b9a7133b8b9685118f28f0e88540e727045b3be2d6`.

Unit/integration tests exercise known optima, all constraints, infeasibility,
slack, error formula, integer error bounds, deterministic expert/model/assignment
generation, baseline capacities, temporal leakage guards, paired win rates,
and failure-preserving aggregation. A full software smoke run uses a deliberately
artificial fixture; all of its results are excluded from BAF claims.

Historical smoke verification: **32 tests passed**. The final smoke artifacts in
`results/validation/` contain **62 completed scenario/trial combinations, 122
batches and 3,610 assignment records**. Artifact replay verifies every capacity,
unique assignment, realised cost and expected cost. All 16 main-method/trial
assignment artifacts are exactly identical across two independent smoke runs.
See `results/validation/audit/artifact_verification.json`. Solver runtimes are
measured and are not expected to be bitwise repeatable. These are software
verification counts, not BAF scientific results.

## Still required

1. Training and the global freeze are complete. Finish all predefined month-7
   evaluation phases without changing the frozen configuration.
2. The real BAF study has been launched: 25 trials, six regimes, full sweeps,
   and 500 scalability solves. Follow `results/baf_corrected/study_status.json`
   and `logs/main.log`. Main evaluation is in progress. The ordered runner continues through reporting,
   tests and the conditional LaTeX build.
3. Complete numerical comparisons, including CI widths and ambiguous secondary
   scenario/narrative claims. The current audit marks those unsupported. The
   automated main-table comparator is implemented; the all-token inventory is
   deliberately conservative, not a claim that every scientific assertion has
   been interpreted or verified automatically.
4. Original bibliography and publication assets (`ijcai19.bib`, `ijcai19.sty`,
   `named.bst`), and a LaTeX toolchain. No manuscript PDF has been compiled.
5. After verified BAF artifacts: integrate tables/figures and revise empirical
   narrative/abstract/conclusion to fit the evidence. The build script prepares
   a clearly marked review copy; it does not certify old prose by replacing
   tables. Seeds, operational assumptions and final hyperparameters must then
   be incorporated into the paper/supplement.

No held-out BAF mean, confidence interval, correlation, win rate or solver runtime
was available when the full study was launched. Software-test output must never
be used to fill these gaps. The generated end-of-study report is
`results/baf_corrected/study_report.md`; it reports actual completion and missing
results rather than assuming that a launched job has finished.
