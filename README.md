# FairDefer

**Current submission scope:** see [submission reproduction and integrity](docs/submission_reproduction.md)
and [the deadline amendment](docs/submission_scope_amendment.md). Main, ablation,
group/capacity sensitivity and the full scalability grid are accounted for;
Pareto is excluded in its entirety. Do not run the historical full-study commands
below over sealed results. Submission-specific reports/manifests live under
`results/baf_corrected/submission/` and `results/baf_corrected/audit/submission*`.

Reproducible implementation of the supplied manuscript's batchwise assignment
method. The author-approved temporal protocol is **0–3 upstream alert/risk
training / 4–5 downstream automated-worker and HEM training / 6 validation /
7 final test**. This corrects the original manuscript's invalid temporal range.
All preprocessing is fitted on the corresponding training split. The upstream
model is applied frozen to months 4–5. All pipeline variants and configurations
are frozen before test evaluation; month-7 outcomes never guide selection.

See [repository audit](docs/repository-audit.md), [protocol and assumptions](docs/protocol.md),
and [numerical audit](results/baf_corrected/audit/manuscript_audit.md).

## Environment

Python 3.11+ is supported; this workspace uses Python 3.13.5. Create an isolated
environment for replication:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pip install --no-deps -e .
```

For development, `.venv/bin/python -m pip install -e '.[test]'` resolves compatible
versions. The initial workspace environment inherited preinstalled scientific
packages; all versions are recorded in run manifests and `requirements.lock`.
Each run records code/config/data hashes and refuses to mix changed inputs.

## Acquire and validate BAF

The official [BAF repository](https://github.com/feedzai/bank-account-fraud)
links to [Kaggle](https://www.kaggle.com/datasets/sgpjesus/bank-account-fraud-dataset-neurips-2022).
Use Base v2, retain its attribution/license, and do not redistribute data in Git.

```bash
.venv/bin/python scripts/prepare_data.py --download --config configs/manuscript.yaml
```

Alternatively place `Base.csv` in `data/raw/`, then omit `--download`. The command
fingerprints the original data and validates months before preprocessing.
The command validates the complete 0–7 temporal range and exact corrected split.
Test prevalence is withheld until final evaluation. The corrected study writes
to `results/baf_corrected/`; earlier blocked/toy artifacts remain historical.

## Experiments

Run the complete ordered study (including a global training/freeze stage):

```bash
.venv/bin/python scripts/run_study.py --config configs/manuscript.yaml
```

Or run the individual stages below. The first stage freezes all model variants
before evaluating anything; subsequent stages reuse those frozen models:

```bash
.venv/bin/python scripts/run_experiments.py main --config configs/manuscript.yaml
.venv/bin/python scripts/run_experiments.py ablation --config configs/manuscript.yaml
.venv/bin/python scripts/run_experiments.py groups --config configs/manuscript.yaml
.venv/bin/python scripts/run_experiments.py capacities --config configs/manuscript.yaml
.venv/bin/python scripts/run_experiments.py pareto --config configs/manuscript.yaml
.venv/bin/python scripts/run_experiments.py scalability --config configs/manuscript.yaml
```

The default is 25 paired trials, all six regimes, 25 experts, 1000 alerts/batch,
20 Optuna trials/model, and 300 seconds/CP-SAT solve. These are substantial runs;
the 64-point Pareto sweep alone requires many thousands of solves. Completed
scenarios are resumed from disk. Failed/infeasible attempts remain in the outputs
and cause a nonzero final exit. There is no hidden test-size reduction.

Restricted labels are the default. For the full-annotation sensitivity run,
copy the configuration, set `restricted_labels: false` and a **new output path**,
then run `restricted`. Never compare these as if they used equal information.

## Artifact generation and paper

```bash
MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python scripts/generate_artifacts.py --results results/baf_corrected --tables-only
MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python scripts/generate_artifacts.py --results results/baf_corrected
.venv/bin/python scripts/build_paper.py --results results/baf_corrected
```

The second command generates tables, publication-quality PDF figures, scatter
and Pareto source CSVs, trial summaries, calibration, correlations, paired win
rates, and a manuscript claim audit. For BAF it first verifies saved paired
inputs and replays expected/realised metrics separately. It also writes
`audit/BAF_verification_report.md` and the explicit
`audit/manuscript_comparison.csv` / `.md`. With no BAF results it writes a
pending report and exits nonzero; it never fills tables with manuscript numbers.

The alert rates are **month-6-derived frozen score thresholds, not test quotas**.
Actual month-7 rates, alert counts and prevalence are retained per trial/lambda
in `audit/test_alerts.csv`. All 25 trials use the same BAF temporal partitions,
but vary model/simulation/observation/batching/capacity seeds; Student-t CIs
measure this conditional trial variation, not uncertainty over independent BAF
datasets. See [the exact protocol](docs/protocol.md).

An independent audit can be requested without fitting or rerouting:

```bash
MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python scripts/baf_verification.py --results results/baf_corrected
.venv/bin/python scripts/verify_artifacts.py --results results/baf_corrected
```

The verifier exits nonzero until all 13,400 preregistered trial-policy scenarios
are present and verified. A partial report is not a publication certificate.
After all 1,200 main trial-policy records exist, `lock_evaluation_results.py`
creates `audit/main_results_manifest.json` and its `.sha256` checksum. The seal
retains exact trial CSV values, fairness definitions, per-batch solver evidence
and raw-file hashes, including unsuccessful results. It refuses to replace a
different existing seal. This is application-level write-once enforcement, not
OS-level immutable storage. Final reporting similarly seals all 13,400 planned
conditions in `audit/all_results_manifest.json`; both seals gate manuscript edits.

For an already-running controller, the audit-only checkpoint can wait for its
main stage to end and then run the post-main tests without restarting evaluation:

```bash
.venv/bin/python scripts/lock_evaluation_results.py --results results/baf_corrected --wait-for-main --post-main-tests
```

Do not launch a second checkpoint watcher if one is already active. The extra
test receipt is `audit/main_evaluation_tests.xml`; it does not replace the full
post-study and post-manuscript test gates. No fitting, scoring or routing occurs
in the checkpoint process.

The separate main-report watcher waits for that seal and test receipt:

```bash
.venv/bin/python scripts/main_stage_report.py --results results/baf_corrected --wait
```

Only one report watcher should run. It independently replays main assignments,
capacities, metrics, alert thresholds and paired inputs without reading unfinished
later-phase results. It writes `audit/main_results_verification.md`,
`audit/main_manuscript_claim_audit.md`, and `audit/main_stage/` machine-readable
completeness, solver/slack, aggregate and paired-comparison artifacts. A linked
write-once `main_results_provenance.json` supplies model references, timestamp
qualification and git/source/config hashes without amending the original seal.
Later real-BAF phase entrypoints wait for `audit/main_stage_certificate.json`;
audit failure blocks them and is retained in `main_stage_failure.json`. This is
an operational validation gate only; experiment settings and phase order are
unchanged. The main-stage certificate does **not** authorize manuscript edits.

The accepted main-stage outputs must not be regenerated. The user-authorized
continuation, saved-prediction validation and comprehensive write-once full-study
publication gate are documented in [later-stage validation](docs/later_stage_validation.md).
The original controller remains the owner of the frozen experiment sequence.
Missing full-study evidence or its seal blocks empirical manuscript replacement.

The final audit also writes model-scenario inventory, baseline-integrity checks,
EO batch inclusion/exclusion reasons, capacity workloads, slack utilisation and
paired utility/fairness differences. `audit/claim_audit.csv` / `.md` provides the
location-indexed claim comparison with explicit evidence statuses.

The frozen-model provenance audit can run after the existing freeze gate without
fitting or rerouting:

```bash
.venv/bin/python scripts/supplemental_audits.py --results results/baf_corrected
```

Its `audit/leakage_audit.json` is explicitly retrospective. The original loader
parsed month-7 labels for binary validity; the fitting/selection guard is
cooperative, not an OS-level data-access barrier. Saved training fit IDs and
observations exclude month 7. Per-model training durations and warning streams
were not individually recorded, so the audit marks them unavailable rather than
inferring measurements from file timestamps.

The complete `run_study.py` command runs artifact generation, replay checks,
the full test suite, then the guarded manuscript build in that order. Use that
controller for the final publication run (completed experiments are reused).
Do not regenerate the verification certificate after the final tests without
rerunning those tests; the build rejects stale or out-of-order evidence.

After the gated manuscript replacement, `build_paper.py` invokes
`finalize_science.py`: the full tests run again into `audit/post_update_tests.xml`,
the manuscript is checked for stale inline empirical numbers/claims, every table
and figure is regenerated from saved observations, and exact final configuration
and artifact hashes are recorded in `audit/final_artifact_hashes.json`.
`audit/research_integrity_summary.md` distinguishes supported, revised and
removed claims from implementation/scientific limitations. No new model scoring,
selection or routing occurs during this finalization. These checks run even if
the IJCAI assets or LaTeX engine are unavailable; PDF packaging is separate.

`build_paper.py` checks provenance, exact completed 25-trial coverage (including
capacity sensitivity), the BAF report/claim comparison, paired-input verification
and the successful post-experiment full test run before
integrating generated fragments. For the complete ordered study it preserves
the pre-results snapshot, updates the manuscript's empirical tables and removes
unsupported old performance assertions before attempting compilation. It never
publishes smoke results. The supplied manuscript also lacks its
`ijcai19.sty`, `named.bst`, and `ijcai19.bib`; these assets and a LaTeX installation
are necessary to compile the full paper. Bibliographic entries are not fabricated
from ambiguous citation keys.

## Tests and complete pipeline smoke check

```bash
.venv/bin/python -m pytest -q
MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python scripts/smoke.py
.venv/bin/python scripts/verify_artifacts.py --results results/smoke
```

The smoke command creates an explicitly named synthetic **TOY_NOT_BAF** fixture
with eight artificial months, fits LightGBM/HEMs, exercises all experiment types,
saves decisions and solver logs, and generates figures/tables. Its two trials,
small teams/batches and reduced sweep are software verification only. They are
not evidence for any manuscript claim. Run it in a new output directory after
changing source files: `--output results/smoke-v2`.

The historical smoke run in this workspace is `results/validation/`: 62 completed
scenario/trial combinations, 122 batches, and 3,610 replay-checked assignments.
All 32 tests passed. BAF scientific runs, manuscript numerical replacement and
PDF compilation remain incomplete; see [current status](docs/status.md).

After the temporal correction, all 37 tests passed in the pre-run checks. The
real ordered study writes live status to `results/baf_corrected/study_status.json`
and stage logs under `logs/`. Its final `study_report.md` includes month/split
counts and prevalence, every main comparison, manuscript differences, test
results, missing claims and compilation status. Launching the study is not
reported as completing it.

## Code and results map

`src/fairdefer/` contains `data`, `groups`, `models`, `experts`, `routing`,
`baselines`, `metrics`, `experiments`, `reporting`, and provenance utilities.
`configs/` holds experiment definitions. Scripts are thin entry points.

Within each result directory:

* `manifest.json`: exact config, data/code hashes, versions, trial/CI definitions;
* `models/<scenario>/`: fitted models, hyperparameters, observed expert labels,
  test prediction bundle and calibration observations;
* `raw/<experiment>/<scenario>/`: batch metrics, trial metrics, per-case assigned
  workers/final decisions and solver JSON (including slack, capacities, failures);
* `processed/`: auditable aggregates, win rates, calibration, correlation, Pareto;
* `tables/`, `figures/`: generated exports, never independently maintained values;
* `audit/`: original numerical-token inventory and source-matched comparisons.

Read only locally generated joblib artifacts; joblib/pickle files are executable
serialization formats. The BAF data and all expert observations here are
synthetic; no results should be described as a real human study.
# Submission deadline amendment (2026-10-01)

The current submission scope is defined by
[docs/submission_scope_amendment.md](docs/submission_scope_amendment.md), not by a
claim that the original full study has finished. The 9,750-evaluation Pareto class
is excluded for deadline/computational reasons before any Pareto result exists.
The original definition remains in the frozen configuration for future work.

The existing controller continues group and capacity sensitivity. Its next
Pareto entrypoint parks **before** experimental computation; an operational
hold receipt distinguishes this from a started/failed Pareto experiment. Do not
start a second original controller or release this hold without explicit approval.

The submission stage runner audits completed ablations, waits for the existing
group/capacity processes, seals each class, replays inputs/assignments, retains
failures and available n, and runs phase integrity tests. It conditionally launches
only the complete, unchanged scalability grid if the predeclared time budget
leaves at least 48 hours for validation after a 24-hour runtime allowance.

```bash
# Start only if no submission stage runner is already active.
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_stage_runner.py
```

Operational status: `results/baf_corrected/audit/submission/stage_status.json`.
Phase evidence: `results/baf_corrected/audit/submission/<phase>/` and
`audit/<phase>_results_manifest.json`. The scope decision is write-once at
`audit/submission_scope_decision.json` with its separate checksum. Neither this
decision nor phase seals authorize a manuscript update. A separate submission
evidence manifest, complete claim reconciliation and final tests remain required.
No original full-study seal is fabricated, and the main/EO seals remain untouched.
