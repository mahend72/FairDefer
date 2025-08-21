# FairDefer — final AAMAS 2027 submission QA

Updated 2026-10-05 UTC. Current source: `AAMAS-manuscript.tex`.
Scope: packaging, formatting and QA only; no empirical experiment was rerun.

## Submission recommendation

**READY TO SUBMIT.**

The **main PDF passes** compilation, page-limit, anonymity, numerical and visual checks.
All 129 tests pass through the versioned AAMAS QA entry point. No blocking LaTeX,
citation, reference, table or figure error remains.

The anonymous supplementary PDF and explicit-allowlist ZIP now pass compilation,
evidence consistency, anonymity and visual inspection. Both main-paper promises
are fulfilled: exact F3 scaling/linearisation in supplement Section 1.3, and full
intervals/additional fairness metrics in Section 3, Tables 1–5. No promise was
silently removed or invented. No main-manuscript edit was needed for this package.
This recommendation covers the inspected files, not portal registration/upload.

## Target and rules

| Item | Status |
|---|---|
| Venue / track / area | AAMAS 2027 / Research Paper Track / SOPS |
| Review | Double blind; anonymous official class option |
| Main-text limit | 8 pages; PASS |
| Additional pages | References only; page 9 |
| Supplement | Anonymous single ZIP, 2,580,390 bytes (2.58 MB); PASS against 25 MB limit |
| Official class, margins, fonts | Unchanged |

Official sources checked on 2026-10-05:
[submission instructions](https://warwick.ac.uk/fac/sci/dcs/aamas2027/guidelines-and-policies/instructions/),
[main-track call](https://warwick.ac.uk/fac/sci/dcs/aamas2027/calls/call-for-main-track/),
and [2027 author kit](https://warwick.ac.uk/fac/sci/dcs/aamas2027/aamas_2027_template.zip).
Source submission ID: 2286. Portal registration/upload was not checked or performed.

## Scientific evidence — sealed and unchanged

Manifest: `results/baf_corrected/submission_evidence_manifest.json`.

SHA256, reverified:

```text
2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154
```

No empirical table, failure, model, seed, configuration, method or evidence
manifest was changed. The retained FairDefer-only figure and its 2,554 frozen
records were consumed unchanged. Read-only verification of all **17,034 internal
artifacts and 65 external provenance files passed with zero issues** at
12:37:32 UTC. Receipt: `packaging/aamas_revision/final_seal_check.json`.

Scope remains: main 1,200 completed; ablations 745 completed and 5 unavailable of
750 planned; group and capacity sensitivity 600 each; scalability 500; EO,
available calibration and solver/slack audits. Pareto remains omitted.
Month-7 label parsing for validity checks remains distinct from exclusion from
audited fitting/selection paths.

## Tests and consistency — PASS

**129 passed / 0 failed / 0 skipped**, rerun after supplementary packaging.
Receipts: `packaging/aamas_revision/final_tests.json` and `final_tests.xml`.

The original legacy test and checker are sealed provenance. They were preserved
byte-for-byte. The versioned `run_tests.py` copies **every original test** to
temporary storage, changing only the obsolete manuscript filename in the one
integration test. Full AST equality verifies that all assertions, fixtures and
logic remain identical. No test is deselected, skipped, xfailed or weakened.
Direct legacy pytest still uses its historical filename; use the current
AAMAS entry point documented below.

The versioned `check.py` retains the sealed aggregate replay, figure-source,
stale-claim, fact-macro, label and reference protections. It checks the actual
AAMAS structure instead of appending an unreferenced historical results section.

- All **150** displayed table values match sealed evidence at printed precision.
- Prose counts, paired differences, percentages, calibration ranges and runtimes
  match frozen facts/processed outputs.
- All **10** active citations resolve; zero duplicate or undefined labels.
- EO CSV equals the eligible frozen FairDefer subset; presentation-output hashes match.
- Original aggregate/table/narrative replay passes in temporary storage only.
- Four corruption probes reject changed table/prose values, duplicate labels
  and undefined citations.

Receipts: `qa.json` and `checker_guards.json` in `packaging/aamas_revision/`.

Supplement-specific QA also passes: all 22 exported CSVs match their source
cells exactly after removing only identifying path columns; all generated table
fragments replay deterministically. The allowlist has exactly 42 files, ZIP
members equal the inspected files, and every included checksum resolves. All
3,650 planned trial records, including five failures, are retained. Checks
confirm 10,216 eligible EO records, 264 exclusions and 2,554 FairDefer records.
No routing/model experiment was invoked. Receipt: `supplement_qa.json`.

## Anonymous supplementary package — PASS

PDF: `packaging/aamas_revision/supplement/supplement.pdf` (**18 pages**).

Submission ZIP: `packaging/aamas_revision/FairDefer_anonymous_supplement.zip`
(**2,580,390 bytes**, below the decimal 25 MB limit).

| File | SHA256 |
|---|---|
| Supplement PDF | `f0718320c08415cb8b9a58bb223ca6ae7285fcc4cb138ce20d9bf478e04f0b5d` |
| Supplement ZIP | `de216a6ebba3ea2dd7e5b55c91a2fe03badac2beb162354a0c1418ed7bef0f99` |

Included sections: additional experimental details (including exact F3/C_ref);
simulated-expert heterogeneity; full main and paired comparisons; all ablations
with actual n and five unavailable evaluations; group sensitivity; capacity
sensitivity; calibration and EO reliability; scalability and solver behaviour;
reproducibility; AI-assistance disclosure. Pareto is explicitly omitted/not run.
UNKNOWN is not relabelled INFEASIBLE. Overall whole-test ECE remains unavailable.
Repeated fixed test cases and the trial-level Student-t CI interpretation are
explicit; no naive IID correlation significance claim is introduced.

The ZIP contains only 42 explicitly allowlisted files, including 22 supporting
CSVs, 12 table fragments, PDF/source, retained EO figure, configuration and
environment details, retained prompt excerpts, README and relative checksums.
It is not the repository or a complete executable training-code distribution.
Private provenance/build logs, models, author information and absolute paths
are excluded. Text, source, CSV, ZIP members and PDF Info/XMP/link metadata were
scanned; no identifying information was found. PDF Author is empty, all fonts
are embedded, and there are no hidden PDF attachments.

All 18 pages were visually inspected: readable tables/math/figure; no overlap,
clipping, unresolved citations/references, or missing symbols. There are **zero
supplement LaTeX warnings**. Private receipts: `supplement_build_receipt.json`,
`supplement_qa.json`, and `supplement_visual_review.md` in
`packaging/aamas_revision/`. The main PDF remains eight main pages/nine total.

AI-assistance disclosure follows the official AAMAS 2027 instructions linked
above: known OpenAI Codex use and its roles are disclosed, along with retained
prompt excerpts and human responsibility. Exact historical model versions and
the complete historical prompt archive are unavailable and explicitly marked
as such; neither was reconstructed or invented. No AI-generated raster figure
is included. Authors should confirm the disclosure against any additional
records they hold; the package does not claim those records were available.

## Build, page count and visual QA — PASS for main PDF

Final inspected PDF:
`packaging/aamas_revision/build/final/AAMAS-manuscript.pdf`.

| Check | Result |
|---|---|
| Main-text / total pages | **8 / 9** |
| References begin | **Page 9**, references-only |
| Appendix pages in main PDF | 0 |
| Compilation | Success, Tectonic 0.17.0; TeX/BibTeX/reference passes |
| Unresolved citations/references | 0 |
| Duplicate labels | 0 |
| Overfull horizontal boxes | 0 |
| Embedded fonts | All |
| Anonymity and Info/XMP metadata | PASS; Author empty, Anonymous Author(s) shown |
| Local paths, usernames, identifying affiliation, attachments | None found in main PDF |
| Tables / EO figure | Readable; no clipping/overlap |
| Missing symbols / question-mark references / lost floats | None |
| Bibliography | All ten cited entries render on page 9 |

All nine pages were visually inspected. Final-build rendered pixels match the
inspected pages. `visual_review.json` records per-page pixel hashes;
`pdf_qa.py` rejects changed appearance pending fresh visual review.
Compact Table 1 was not made smaller. The six-panel EO figure is unchanged and
readable. Legitimate cited authors and official conference editors are not
treated as disclosures of paper authorship.

Redundant prose was condensed and overflowing lines rephrased; no empirical
value changed. A page break puts references after the eight main pages.
Page 8 has spare content space, not a changed margin or concealed overflow.
The unmodified official class identifies itself as 2026/06/27 v2.19.

| File | SHA256 |
|---|---|
| Final PDF | `50ad09ca63eea86a23bab1403c339f8a13908d1c51a5b20c9f3b53b52eb96a34` |
| Manuscript | `64f9a0d3056ca922fd5d415f483468f8ac89dc189eab68f2a2bc89747600aea2` |
| Bibliography, unchanged this QA | `f24d75bb932007691d07dffc6c117ff44bce98db487761a55a1e354e237a5789` |
| Official kit ZIP | `e70e88d36fd96db0777b9d00a1cd0bd1eecbbb28619e9e723dcf207a9bc6ce2a` |
| Official class | `e88c8e3e5fd1e39f93a2a4fa5b664e125b67487996b4236668206acf5c70ca7e` |
| Official bibliography style | `8ec002c927068bfc5b3cfe71b66aa4767b9e485530ac3c67ba5c064df4c2e6ac` |

## Every remaining warning

The [complete individual warning inventory](../../../packaging/aamas_revision/warning_inventory.md)
lists every diagnostic with log location, classification and assessment.
Logs and console output are beside the final PDF. No warning was suppressed.

| Warning | Count | Classification / resolution |
|---|---:|---|
| Former horizontal overflows | 51 → 0 | Resolved with prose/line rephrasing, not font or margin changes |
| Underfull vertical boxes | 5 | Harmless; spacing inspected |
| Underfull bibliography horizontal boxes | 5 | Harmless URL/justification spacing; not clipped |
| Reference-column overfull vertical box, 1.541 pt | 1 | Harmless internal balancing diagnostic; no page-edge overflow |
| CCS-concepts advisory | 1 | Harmless inherited ACM warning; official AAMAS sample omits CCS and venue instructions do not require it |
| Empty publisher addresses | 8 | Harmless optional metadata omissions |
| Missing pages: ke2017lightgbm, madras2018predict | 2 | **Should fix**, non-blocking metadata verification; primary URLs and complete identifying citations render |
| TMLR volume/number and page warnings: pearson2026uncertainty | 2 | Harmless for linked unpaginated article; no fictitious fields added |

Totals: **0 blocking TeX warnings, 2 should-fix metadata warnings, 22 harmless
warnings**. Tectonic also prints font-request traces prefixed “warning”; these
are not missing-font errors. All fonts are embedded. No bibliography metadata
was invented to quiet diagnostics.

## Reproduction commands — QA/build only

From the repository root:

```bash
MPLCONFIGDIR=/tmp/fairdefer-mpl PYTHONPATH=src .venv/bin/python -B packaging/aamas_revision/check.py
MPLCONFIGDIR=/tmp/fairdefer-mpl PYTHONPATH=src .venv/bin/python -B packaging/aamas_revision/check_guards.py
.venv/bin/python -B packaging/aamas_revision/run_tests.py
XDG_CACHE_HOME=/tmp/fairdefer-packaging.PD7e0r/cache .venv/bin/python -B packaging/aamas_revision/build.py --kit /tmp/fairdefer-aamas-qa.sZabig/official --tectonic /tmp/fairdefer-packaging.PD7e0r/tectonic
.venv/bin/python -B packaging/aamas_revision/pdf_qa.py
XDG_CACHE_HOME=/tmp/fairdefer-packaging.PD7e0r/cache .venv/bin/python -B packaging/aamas_revision/make_supplement.py --tectonic /tmp/fairdefer-packaging.PD7e0r/tectonic
.venv/bin/python -B packaging/aamas_revision/check_supplement.py
sha256sum results/baf_corrected/submission_evidence_manifest.json
```

Build paths identify this environment's downloaded official kit and cached
engine. On another machine supply equivalent paths. No experiment or figure
derivation is needed. The packaging README documents the versioned QA contract
and separately retains historical superseded results.

## Remaining blocking issues

None in the inspected main PDF and anonymous supplementary ZIP. The two
non-blocking main-bibliography metadata warnings listed above remain disclosed.
The scientific evidence manifest, main source and main PDF hashes are unchanged.
No submission-portal upload was performed or verified.
