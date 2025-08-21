# Packaging-only continuation

Do not run experiments or overwrite sealed evidence. The original 13,400-evaluation
plan is not complete. The amended submission accounts for 3,650 evaluations,
including five unavailable ablation trials, and excludes the entire Pareto class.

Scientific replication instructions remain in `README.md`, `docs/protocol.md`,
`docs/submission_reproduction.md`, and the sealed manifest. They cover the environment,
dataset, temporal split, root seed 20260924, 25 derived trial seeds, original commands,
and report generation. Run any independent replication in a separate checkout/output
directory, never over this study. Historical full-study commands are not instructions
to resume Pareto. The controller was terminated on 2026-10-04; the older sealed
reproduction document's parked-controller description is superseded by
`audit/submission_controller_shutdown.json`.

## New packaging files, separate from the empirical seal

- `ijcai19.bib`: reconstructed from primary publisher/author metadata; not the
  unrelated example bibliography in the author kit. Three misleading citation
  keys in the manuscript were corrected. No empirical values changed.
- `named.bst`: byte-identical copy from the official 2026 IJCAI author kit.
- `packaging/vendor/FormattingGuidelines-IJCAI-ECAI-26/`: original official kit,
  retained for inspection. **Not adopted as the target venue/template.**
- `packaging/qa.py`: validates active citations, original scientific text equality
  apart from citation identifiers/comments, frozen source hashes, and invokes
  deterministic manuscript consistency replay in temporary storage.

Existing sealed scripts, tests, configs, README and reporting fragments were not
edited. New QA receipts go under `audit/packaging/`, not over the previous finalization
receipts. The full evidence verifier passed after packaging began; its 17,034
internal and 65 external file inventory was unchanged.

## Validation commands

```bash
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B scripts/submission_evidence.py --verify-only
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B -m pytest -q --junitxml=results/baf_corrected/audit/packaging/tests.xml
OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/fairdefer-mpl .venv/bin/python -B packaging/qa.py
```

The checker replays generated tables/facts into temporary storage; it does not
retrain, route, rescore, recalibrate or overwrite any sealed artifact. The accepted
EO figure remains byte-identical to its frozen source. Keep the old finalization
receipts as historical records; the readiness report is the current packaging status.

## Dependency provenance and build attempt

Official kit source: https://www.ijcai.org/authors_kit links to
https://www.ijcai.org/sites/default/files/Guidelines/FormattingGuidelines-IJCAI-ECAI-26.zip

The intended venue/year/track is still unconfirmed. Do not infer it from old IJCAI-19
comments or apply an arbitrary page limit. No authentic `ijcai19.sty` was found in
the repository, likely earlier-project folders, or the official historical URLs
checked. The current kit was not renamed to impersonate the 2019 style.

Portable Tectonic 0.17.0 was downloaded from the official release:
https://github.com/tectonic-typesetting/tectonic/releases/tag/tectonic%400.17.0

Linux musl archive SHA256:
`8533d07f9ccbd7a65824b9e0459041bca34af1eb33daba48f59215593753a3b7`.
The release API's published digest matched. Binary and TeX cache are isolated in
`/tmp/fairdefer-packaging.PD7e0r/`; the scientific Python environment is untouched.

Actual build command:

```bash
XDG_CACHE_HOME=/tmp/fairdefer-packaging.PD7e0r/cache /tmp/fairdefer-packaging.PD7e0r/tectonic --untrusted --keep-logs --keep-intermediates --outdir results/baf_corrected/audit/packaging Fairdefer-manuscript.tex
```

The first attempt could not fetch the bundle inside the network sandbox. The
approved network retry fetched standard TeX resources, ran the engine, and stopped
at missing `ijcai19.sty`. No PDF exists. Do not declare layout, PDF metadata,
page-limit, citation rendering or venue compliance passed. After the intended
venue is confirmed, obtain its actual kit and use its prescribed engine/build
sequence. The existing source requests a 2019 template; current IJCAI requirements
are only conditional reference information, not a certification for this submission.
