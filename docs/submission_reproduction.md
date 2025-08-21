# Deadline-amended submission: reproduction and integrity

The original experimental source and `configs/manuscript.yaml` remain frozen.
The original full study is **not complete**: its entire Pareto class is excluded
under the timestamped [scope amendment](submission_scope_amendment.md). This is
a post-main scheduling amendment, not an original preregistration claim.

Included original phases: main (1,200), ablation (750), groups (600), capacities
(600), scalability (500). Scalability passed the prospectively recorded
deadline-headroom launch rule and completed its entire grid. The five ablation
failures remain in the 3,650 planned denominator; no full-trial metric is imputed.

## Existing evidence: do not rerun experiments

The controller is parked before the excluded Pareto computation. Its status may
name the Pareto command, but `audit/submission_pareto_hold.json` records that no
evaluation started. Do not release the hold for this submission.

Use the following read-only checks on sealed evidence:

```bash
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_evidence.py --verify-only
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_consistency.py --manuscript Fairdefer-manuscript.tex
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B -m pytest -q --junitxml=results/baf_corrected/audit/submission_postupdate_tests.xml
```

The consistency checker regenerates tables/facts/figure-source comparisons in a
temporary replay directory, never over a sealed artifact. Its fresh audit receipt
is outside the sealed evidence set. Do not rerun report generators over sealed
outputs, and do not invoke the original full-study manuscript gate as if Pareto
had completed.

## Commands used before the submission evidence seal

The original controller completed groups and capacities; a single
`submission_stage_runner.py` watcher sealed and replayed each included later
phase and invoked unchanged scalability only after the fixed time rule passed.
Do not launch another watcher. The actual scalability command and launch
decision are retained in that script and `audit/submission/`.

```bash
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_report.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_claims.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_narrative.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_consistency.py
# Document claim review, then run all tests AFTER required reports exist.
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B -m pytest -q --junitxml=results/baf_corrected/audit/submission_preseal_tests.xml
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_evidence.py
```

These commands derive reports; they do not train, predict new test values, solve
routing problems, recalibrate, or select configurations. After sealing, the paper
includes `submission/facts.tex` and `submission/results.tex`, which in turn include
generated tables and the byte-identical accepted EO figure. All facts reference
their source in `submission/processed/prose_facts.json`.

## Fresh independent replication

Do not overwrite this study. Use a separate checkout/output directory with the
frozen source/config snapshot and the same Base.csv checksum, locked package
versions, and original seed. Environment/data commands are in README. Run main,
ablation, groups, capacities, then scalability with the original configuration
and submission scope amendment. Preserve failures and wall-time-limited solver
variation; bit-for-bit assignment identity across hardware is not promised.
Keep Pareto excluded rather than silently changing its grid. No seed selection
or test-dependent tuning is permitted.

## Interpretation and packaging

Primary Cost/100 is realised cost **per 100 alerts**, not the solver objective or
whole-stream cost. All 25 trial records are retained, including unavailable
metrics. Student-t intervals use finite available n and quantify model/simulation
variation on fixed BAF examples, not independent dataset sampling. UNKNOWN is
not INFEASIBLE. Zero slack does not imply exact continuous or realised fairness.

Month-7 labels were parsed for validity but excluded from audited fitting and
selection. Whole-test overall ECE is unavailable; no group-ECE average is used.
The main/EO seals and phase certificates are application-level write-once hashes,
not operating-system WORM storage. Git commit identity is unavailable in this
workspace; source/config/data/package hashes provide provenance.

LaTeX packaging is separate. The original source requests `ijcai19.sty`,
`named.bst` and `ijcai19.bib`; these were not supplied. The original citation keys
include ambiguous/mismatched author-year names and require source verification,
not invented BibTeX entries. A system TeX installation was attempted but sudo
requires an interactive password. After authentic assets/toolchain are supplied:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error Fairdefer-manuscript.tex
```

The actual target venue/track, page limit, anonymity rules and exact deadline
still require confirmation. A scientifically reconciled source is not by itself
a submission-ready PDF or a verified bibliography.
