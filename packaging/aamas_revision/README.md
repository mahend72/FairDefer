# AAMAS reviewer-facing revision: issues 11–20

## Current final-QA entry points (2026-10-05)

The sections below retain the earlier revision/build history. The current
submission PDF is `build/final/AAMAS-manuscript.pdf`; current results are in
`final_tests.json`, `qa.json`, `final_pdf_qa.json`, `checker_guards.json`,
`warning_inventory.md`, and `final_seal_check.json`.

```bash
MPLCONFIGDIR=/tmp/fairdefer-mpl PYTHONPATH=src .venv/bin/python -B packaging/aamas_revision/check.py
MPLCONFIGDIR=/tmp/fairdefer-mpl PYTHONPATH=src .venv/bin/python -B packaging/aamas_revision/check_guards.py
.venv/bin/python -B packaging/aamas_revision/run_tests.py
XDG_CACHE_HOME=/tmp/fairdefer-packaging.PD7e0r/cache .venv/bin/python -B packaging/aamas_revision/build.py --kit /tmp/fairdefer-aamas-qa.sZabig/official --tectonic /tmp/fairdefer-packaging.PD7e0r/tectonic
.venv/bin/python -B packaging/aamas_revision/pdf_qa.py
sha256sum results/baf_corrected/submission_evidence_manifest.json
```

The build command above records this environment's exact paths. On another
machine supply the extracted official 2027 kit to `--kit` and Tectonic 0.17.0
to `--tectonic`, with its TeX resources already cached (the build is offline).
Neither these QA commands nor the build runs an empirical experiment.
Do not rerun `derive.py` for final QA; consume its retained CSV/PDF outputs.

Both original `tests/test_baf_verification.py` and
`scripts/submission_consistency.py` are sealed provenance. `run_tests.py`
therefore runs a temporary copy of **every original test**, changing only the
obsolete manuscript filename in the one integration test. The full AST is
checked to ensure all assertions/logic are identical. This AAMAS entry point
passes **129 tests, 0 failures, 0 skips**. Direct legacy pytest invocation still
uses the historical filename; use the versioned entry point above. Nothing is
silently deselected, xfailed or skipped.

`check.py` retains the sealed checker’s aggregate, figure, provenance, stale
claim, macro and reference protections, but checks the actual AAMAS structure
and 150 embedded table values instead of requiring obsolete full-fragment
inputs or appending an unreferenced historical results section. It also checks
empirical prose against frozen facts. `check_guards.py` separately confirms
rejection of changed table/prose values, duplicate labels and undefined citations.
These four corruption probes are QA checks, not four additional experimental
trials or part of the 129-test count.

All nine final PDF pages were inspected. Main text occupies eight pages;
references start on page nine. No horizontal overflows remain. See the
readiness report for the exhaustive remaining warning classifications and
the verified anonymous supplementary attachment promised by the main paper.

## Anonymous supplementary package (2026-10-05)

`supplement/supplement.pdf` contains 18 inspected pages. Submit the single
`FairDefer_anonymous_supplement.zip` (2,580,390 bytes, below 25 MB), not this
directory or the repository. Its 42-file explicit allowlist includes the PDF,
source, generated table fragments, 22 anonymised supporting CSVs, the retained
EO figure, configuration/environment details, retained prompt excerpts and a
relative-path checksum inventory. Private build/provenance receipts remain
outside the ZIP. The main manuscript and scientific evidence were not changed.

```bash
XDG_CACHE_HOME=/tmp/fairdefer-packaging.PD7e0r/cache .venv/bin/python -B packaging/aamas_revision/make_supplement.py --tectonic /tmp/fairdefer-packaging.PD7e0r/tectonic
.venv/bin/python -B packaging/aamas_revision/check_supplement.py
```

These commands only package retained outputs and compile/check presentation;
they do not run experiments. Supply a corresponding cached Tectonic path on
another machine. Rebuilding requires a fresh visual review if rendered pages
change. Current receipts are `supplement_build_receipt.json`,
`supplement_qa.json` and `supplement_visual_review.md`. Both main-paper promises
(exact F3 scaling and complete intervals/fairness metrics) are fulfilled.
Historical model-version and complete prompt-archive gaps are explicitly
disclosed; no missing AI-use information was reconstructed.

## Historical reviewer-facing revision record

These files are **post-hoc descriptive analyses and packaging**, not a new
confirmatory experiment or replacement submission evidence seal. No model,
simulator, routing solve or test-outcome generation is invoked by `derive.py`.
The original submission manifest remains
`2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154`.

## Descriptive expert heterogeneity (supplementary source tables)

`derived/expert_heterogeneity.csv` contains all 3,750 expert/population records:
25 humans on each of 150 main trial/regime alert populations (25 trials × six
operating regimes). It records case counts, positive/negative denominators,
TPR, FPR, accuracy and realised Cost/100, as well as trial, seed and source.
`derived/expert_pool_summary.csv` contains all 150 within-pool summaries.
These detailed tables are supplementary material, not additional main-paper tables.

Inputs are the existing `models/t*_ar*_l*_j25/test_inputs.joblib` bundles,
specifically `y_eval` and columns 1–25 of `decisions_eval`. No simulator or model
is called. Each input is checked against the sealed manifest before use.
Automated worker 0 is excluded. All retained human opinions on the shared alert
population are included, regardless of which worker was actually assigned.
Therefore rates are not conditioned on the router's worker selection.

TPR and FPR are computed within each expert/population, then the main sentence
reports extrema across these records. They are not population confidence bounds.
Within each pool, pairwise disagreement is the mean over all 300 unordered
human pairs and all its alerted cases. If a case has k positive opinions, its
disagreeing-pair fraction is k(25-k)/300. The manuscript reports the median of
the 150 pool-level means, **not** an IID significance estimate. The same cases
and expert pools can occur across regimes; records are not independent samples.

Verified descriptive values:

- TPR range: 0.14749262536873156–0.9931129476584022.
- FPR range: 0.008206686930091186–0.7598385469223007.
- Accuracy range: 0.3373243102550755–0.9772369836934028.
- Median pool-mean pairwise disagreement: 0.29336153013437055.
- Within-pool TPR-span median: 0.6603240819955152.
- Within-pool FPR-span median: 0.40161124292251177.

The main paper uses just one sentence, with TPR/FPR rounded to four decimals
and disagreement to 29.34%. No requested heterogeneity statistic required
inventing or regenerating an expert response.

## EO figure

The original sealed CSV is
`results/baf_corrected/submission/figures/eo_scatter_source.csv`.
The only plotting filters are the existing `included` flag and membership in
`{FairDefer-0.02, FairDefer-0.05}`. All 2,554 eligible FairDefer records are retained
in `derived/eo_fairdefer_source.csv`, spanning 12 regime/setting strata. The original
all-method audit remains 10,216 eligible / 264 excluded. No eligibility rule,
correlation definition, grouping, pooling strategy or point coordinate changes.

`derived/eo_fairdefer.pdf` is a new presentation-only figure; the original sealed
figure is untouched. Correlation ranges are taken from the frozen correlation
table, not reselected/redefined. The caption now agrees with the plotted methods.

`derived/provenance.json` records input/output checksums and generator checksum.
It is separate from, and does not expand, the immutable submission evidence seal.

## Bibliography and grouping provenance

`aamas_refs.bib` preserves the previously verified metadata and adds
`keswani2021unbiased`. Authors, title, AIES 2021 venue and DOI were verified in
the [author-hosted paper](https://cdn.amazon.science/d9/57/c26da8304c0fb32f60be0bf6eb80/towards-unbiased-and-accurate-deferral-to-multiple-experts.pdf).
The publisher-deposited [Crossref record](https://api.crossref.org/works/10.1145/3461702.3462516)
confirms pages 154–165 and DOI 10.1145/3461702.3462516.
The paper-index lookup did not contain this work; authoritative sources were used.

`pfrommer2024workload` and `alves2024deccaf` were replaced by the verified
`alves2024costsensitive`; the stale uncertainty key was replaced by
`pearson2026uncertainty`. No invented generic allocation citation was added.

The age rationale is recorded in frozen `docs/protocol.md`, “Groups and capacity,”
and verified in the [BAF authors' datasheet Q17](https://raw.githubusercontent.com/feedzai/bank-account-fraud/main/documents/datasheet.pdf).
It specifies the same <50 / >=50 threshold for experimental fairness groups.
No legal or normative policy justification was inferred.

## Reproduction and QA

From the repository root, with outputs outside all sealed directories:

```bash
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B packaging/aamas_revision/derive.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B packaging/aamas_revision/check.py
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B -m pytest -q -p no:cacheprovider
sha256sum results/baf_corrected/submission_evidence_manifest.json
```

The existing test suite currently has **128 passed / 1 failed / 0 skipped**.
The failure reads the removed `Fairdefer-manuscript.tex` filename. It was not
hidden by an alias or a test change. The existing aggregate replay passes.
The legacy manuscript checker expects complete generated-result inputs and
appends the historical `results.tex` even when absent from the AAMAS document,
thereby also reporting cross-document label collisions. It does not pass on
the compact AAMAS source. `check.py` reports this limitation explicitly while
directly verifying all 150 displayed table values, new descriptive values,
EO row identity, actual source labels and citation resolution.

The actual repository manuscript remains `AAMAS-manuscript.tex` (hyphen).
Compilation uses unmodified assets from the
[official AAMAS 2027 kit](https://warwick.ac.uk/fac/sci/dcs/aamas2027/aamas_2027_template.zip),
ZIP SHA256 `e70e88d36fd96db0777b9d00a1cd0bd1eecbbb28619e9e723dcf207a9bc6ce2a`.
Build with that kit's `aamas.cls`, `ACM-Reference-Format.bst` and `by.pdf`
available to TeX, and the repository-relative `packaging/` figure path intact.
The class, margins and global font settings were not modified. Redundant prose
was removed; Table 2's local `scriptsize` override was removed for readability,
restoring the default size rather than shrinking the template to fit.

No claim of all-tests-passing or unconditional submission readiness is made.

## Final revision build and checks (2026-10-05)

`build/AAMAS-manuscript.pdf` compiled successfully with Tectonic 0.17.0 and
the official class: **8 pages containing main text, 9 pages total**. References
begin on page 8 and continue on the references-only page 9. Before this revision,
main text extended onto page 9 and no research bibliography rendered.
All ten active citation keys resolve, with no undefined citations/references
or multiply-defined labels in the final log. The final PDF author field is empty;
the text and Info/XMP metadata contain no checked author/local-path identifiers.
All pages were visually inspected, including the updated six-panel figure.

Final PDF SHA256:
`3446830ffbf6279b67ae3667d331e4953918ff9810c25a7261d453ce7bc28ab5`.
Manuscript SHA256:
`edd60a79a4a78b8df444cc4131b5ddc16317355c791759e9167c6bbb0426e827`.

`qa.json` records passing direct AAMAS checks (150 unchanged table numbers,
heterogeneity summaries, 2,554 plot records, ten citations, zero actual duplicate
labels), passing original aggregate replay, and the separately reported legacy
checker incompatibility. `tests.xml` preserves 128 passed / 1 failed / 0 skipped.
All eleven frozen experimental source hashes match; the submission seal is unchanged.

The build retains 51 overfull horizontal-box warnings (maximum 21.29045 pt),
underfull-box warnings, a class CCS-concepts warning, and 12 bibliography-style
warnings about omitted address/page fields or inapplicable TMLR volume/page fields.
Missing bibliographic fields were not invented to suppress warnings. The former
90.87-pt overlapping metric paragraph has been replaced with an equivalent compact
definition. These remaining layout/style warnings and the legacy QA tooling must
not be described as a clean all-gates-passing submission certification.

## Post-hoc analyses after evidence freeze (2026-10-05)

Read-only derived analyses of frozen artifacts (no retraining, no reruns); outputs
live in `derived/fairness_paired/`, `derived/hem_diagnostics/` and
`derived/capacity_utilisation/`, each with a `provenance.json` (input SHA256s
verified against the sealed manifest). Generators:
`derive_posthoc_fairness.py` (paired FairDefer-minus-DeCCaF EO/deferral
differences, Student-t CIs) and `derive_posthoc_hem_capacity.py` (HEM-FN/FP
Brier/ECE/AUROC from retained held-out `test_inputs.joblib`; capacity
utilisation from retained `assignments.parquet`/`solver.json`). Run with
`PYTHONPATH=src .venv/bin/python -B packaging/aamas_revision/<script>`.
The main paper's Table 2, two sentences and the supplement Section 9 consume them;
`check.py`/`check_supplement.py` verify them.
