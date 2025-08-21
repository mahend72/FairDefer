# Main-stage reporting source provenance

The five Python files in this directory reproduce the exact reporting-code
contents whose SHA256 values appear in the existing `main_stage_certificate.json`.
They were reconstructed by reversing only the later-stage reporting extensions,
then verified against those pre-existing hashes. All five comparisons passed.
This is explicitly a hash-verified reconstruction, not an assertion that these
copies were saved before the main evaluation or before the reporting edits.

The corresponding live scripts now enforce the comprehensive full-study seal,
preserve historical leakage receipts, verify rather than regenerate the main
seal, and avoid overwriting sealed paper tables/figures. No frozen experimental
source in `src/fairdefer`, configuration, model or empirical result was changed.
Other script hashes in the main certificate still resolve at their original
paths. The main certificate and all its sealed result/report files are untouched.
