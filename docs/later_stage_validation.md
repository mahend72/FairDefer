# Continuation after the accepted main seal

The main-stage SHA256 remains
`0836fe30f18d1e1731dc00c306cca4523c11fe9ed0652f049bab7845090c2d34`.
`audit/later_stage_resume.json` records the integrity checks and user-authorized
release of the operational hold. The old hold JSON was preserved, not discarded.
The original controller continues ablations, groups, capacities, Pareto and
scalability in its frozen order. Do not restart it or rerun completed main results.

Main raw results and certified main audits/aggregates are read-only. Reporting
extensions do not change any experimental source, model, configuration, seed,
solver setting, metric, calibration bin or statistical procedure.

## Saved-prediction analysis

```bash
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python scripts/validate_frozen_predictions.py --results results/baf_corrected
```

Outputs are separate write-once files under `audit/prediction_validation/`.
The main seal is verified before and after derivation. The report retains all
EO batches, eligibility reasons, group positive counts/masses and per-regime,
per-method correlations. It adds no pooled correlation or post-hoc filtering.

Calibration uses the frozen ten-bin ECE and Brier definitions. Group-level
whole-test/alerted values are retained. Overall alerted metrics can be replayed
from saved predictions. Whole-test Brier can be reconstructed by weighting
disjoint group scores. Whole-test overall ECE cannot be reconstructed from
group ECEs because the original runner did not retain all-test scores/bin
sufficient statistics. It remains explicitly unavailable; no test rescoring,
recalibration or altered binning is performed.

## EO reconciliation without changing the analysis

```bash
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python scripts/eo_reconciliation.py --results results/baf_corrected
```

This audit consumes the accepted prediction-validation seal. It compares every
batch identity, inclusion flag, exclusion reason, sample count and EO gap against
the earlier sealed main eligibility audit. The accepted 10,216 eligible records
and 264 exclusions are preserved; no new pooling or filtering is performed.
`audit/eo_reconciliation.md` retains all predefined method/regime correlations,
the exact definitions and links to the plot source and group counts/masses.

Two questions remain separate: (A) mean realised-EO changes relative to a baseline
and (B) expected-versus-realised batchwise EO reliability. Improvement in A is not
evidence for B. The accepted weak/negative FairDefer correlations contradict the
manuscript's qualitative claim that expected EO closely tracks realised EO. The
final report must retain that classification. No new numerical definition of
"closeness", correlation significance test or pooled replacement is introduced.

The original manuscript coefficients remain untouched for final reconciliation.
Overall whole-test ECE is labelled **Not available from retained frozen outputs**.
The reconciliation report is a separate write-once audit, not a manuscript edit
or certification of the unfinished full study.

## Final publication gate

The original controller still generates full-study outputs and runs tests after
all planned phases. A raw-result seal alone no longer permits publication.
The complete verification report, full claim audit, final training audit,
generated paper tables and figures must exist before the comprehensive seal:

```bash
.venv/bin/python scripts/full_study_seal.py --results results/baf_corrected
.venv/bin/python scripts/full_study_seal.py --results results/baf_corrected --verify-only
```

Do not call the sealing command until the scientific evidence and complete claim
audit exist. It deliberately refuses partial studies. These commands do not
create missing evidence or authorize incomplete comparisons. The controller's
publication step stays blocked if any required evidence or the full seal is
missing. Final manuscript review and post-experiment tests remain required.

After sealing, table checks replay into a temporary directory. They never repair
or overwrite a discrepant sealed table. Figures and their source files remain
sealed and are hash-verified. The final training-provenance replay uses
`audit/full_training/`, preserving the main-stage retrospective leakage receipt.
The loader-parsing versus fitting-influence distinction remains unchanged.

Run development checks separately from the final post-experiment test receipt:

```bash
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -m pytest -q --junitxml=results/baf_corrected/audit/later_stage_development_tests.xml
```

Development tests do not certify unfinished experiments. No full-study manifest
or empirical manuscript update should be claimed while phases remain incomplete.

## Failed required batches and planned-denominator accounting

The ablation record `t01_ar0.05_l0.285_j25_age_balanced_n1000_All`
has an observed batch-3 `UNKNOWN` without an incumbent after 300.014964154 s.
This is not proven `INFEASIBLE`. Its raw logs, partial assignments and unavailable
full-trial metrics are retained, together with the checksum-linked receipt under
`audit/observed_failures/`. It has not been retried or assigned imputed metrics.

All 25 planned trials remain in the denominator. If this is the only failure in
its condition at completion, its descriptive aggregate has **n=24 of 25**, not
25. The frozen Student-t formula uses the available finite observations; it is
not evidence of identical coverage with a 25-trial comparison. Verification
reports display planned, observed, completed and metric-specific counts, while
incomplete paired comparisons remain gated. Solver inventories distinguish
OPTIMAL, FEASIBLE, UNKNOWN without an incumbent, INFEASIBLE and MODEL_INVALID;
missing outputs alone do not prove an implementation failure.

Sealing and publication are separate decisions. Once every planned outcome is
accounted for and input checks pass, evidence including failed trials can be
sealed without imputing results. `all_scenarios_accounted_for` does not mean
`study_complete` (complete metrics) or publication approval. The existing
strict publication/comparison gates remain unchanged. Failure receipts are
included in the full-study checksum inventory. No seal is created for an
unfinished study.
