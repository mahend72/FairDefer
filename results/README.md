# Result provenance

`baf_corrected/` is the active author-approved real BAF study: upstream months
0–3, downstream months 4–5, validation month 6, final test month 7.

`manuscript/` contains the initial blocked-protocol audit, not experimental
results. `smoke/` and `validation/` contain earlier software-test fixtures, not
BAF evidence. Their original manifests/data/audits are retained as historical
records and have not been rewritten to pretend they used the corrected protocol.
References to the original temporal error in those archives are not active
experimental specifications. Never combine their rows with `baf_corrected/`.

Follow the real run through `baf_corrected/study_status.json` and
`baf_corrected/logs/`. A `frozen.json` file is written only after every model
variant is trained without test data. Month-level/split prevalence, main results,
and subsequent experiment outputs are produced during final evaluation.
