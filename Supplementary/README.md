# FairDefer numerical supplement

Mahender Kumar and Carsten Maple | Findings of AAMAS 2027

Run python build.py from this directory with pandas, numpy and scipy installed. Run python render.py with reportlab installed to rebuild the PDF. SHA256SUMS covers the local input snapshots. Inputs are CSV exports from https://github.com/mahend72/FairDefer, retrieved from the default branch. For exact source paths see sources.csv. The package reanalyses existing aggregate records. It does not rerun allocation, generate new labels or rerun bootstrap simulations.

S1 gives equal-weight trial means and the underlying 600 trial-policy values. Age codes follow src/fairdefer/groups.py. Age rates were recovered for each trial using group sizes, total referrals and the absolute rate gap. For groups of sizes n0,n1, with D total referrals and gap g, enumerate the two candidates d0=n0*(D +/- g*n1)/(n0+n1), retaining integer counts satisfying both equations within numerical tolerance. All 600 solutions were unique. The 450 main-policy results agree with saved group rates. The 150 F1-only rates are derived using the same alerted cohort and age counts as the matched main run. Direct F1-only case assignments were not inspected.

S2 uses two-sided paired Student t intervals without multiplicity correction. S2_missing contains every failed ablation. S2_sensitivity removes the unique exceptional trial in its own regime or keeps pairs with both optimal fractions equal to one. S4 uses the saved group checks for FairDefer-0.02. F2 redundancy is sufficient to rule out an extra feasible-set restriction in those batches. It does not establish unique solver outputs.

S3 contains 288 statistic-level records and the counts recomputed from the observed values and both endpoints, never the legacy inside_95_band field. The original strata_accounting.csv contains negative inside counts. Use S3_counts instead. S5 reports the original mean observed-to-expected ratio minus one in percent. S6 reports across-batch sample SDs. The within-batch simulation SD is a different quantity.

See the original repository scripts eo_bootstrap_analysis.py, eo_bootstrap_core.py, eo_conditional_bootstrap.py, eo_conditional_core.py under scripts/ and the reports and provenance JSON files under results/rebuttal_2026/eo_bootstrap/. Full solver logs, the complete original manuscript supplement, per-case assignments and training data are outside this numerical addendum. Retain prior supplementary content on integer encoding, capacities, ablations and solver diagnostics.
