# Initial audit (2026-09-24)

The only supplied file is `Fairdefer-manuscript.tex` (47,666 bytes).
The `.git`, `.agents`, and `.codex` mounts are empty; this is not a working Git
repository. There is no implementation to preserve, dataset, README, environment,
configuration, test, result artifact, or figure. `ijcai19.bib`, `ijcai19.sty`,
`named.bst`, and `fig2.png` referenced by the manuscript are absent.

| Specification component | Initial implementation | Planned module |
|---|---|---|
| Temporal BAF ingestion and leakage guards | Missing | `data.py` |
| Risk/alert LightGBM, Optuna, calibration | Missing | `models.py` |
| Structured synthetic experts, capacities, observations | Missing | `experts.py` |
| Group definitions | Missing | `groups.py` |
| HEM-FN/FP and WorkerRates | Missing | `models.py` |
| Cost, C1/C2, F0–F3, slack, CP-SAT | Missing | `routing.py` |
| OC, FR, Random, OvA, DeCCaF | Missing | `baselines.py` |
| Realised/expected metrics and confidence intervals | Missing | `metrics.py` |
| Paired trials, sweeps, scaling, provenance | Missing | `experiments.py` |
| Tables, plots, numerical-claim audit | Missing | `reporting.py` |

## Issues requiring explicit treatment

1. **Resolved temporal error:** official BAF datasheet Q7 gives month range
   [0,7], Q25 eight months. The author approved 0–3 upstream / 4–5 downstream /
   6 validation / 7 test. The active configuration, code and manuscript now use
   this split; original blocked-run artifacts are historical evidence only.
   Source: https://github.com/feedzai/bank-account-fraud/blob/main/documents/datasheet.pdf
2. Age cutoff is unspecified. Use the dataset authors' cutoff: young <50,
   senior >=50 (datasheet Q17), exposed in configuration.
3. Expert distribution, synthetic grouping, capacity distribution, penalties,
   cost reference, trial meaning, and CI method are unspecified. Document
   operational choices before looking at test results.
4. Cost-weighted log loss does NOT itself yield calibrated posterior risks.
   Undo the class-weight odds shift, then fit calibration on validation only.
5. F2 divides by all group alerts; reported concentration divides by human
   deferrals. Preserve both. A concentration cap does not bound the reported
   metric by the same alpha.
6. Group-to-batch bounds in F1/F3 do not equal pairwise reported disparities.
7. Expected fairness does not guarantee realised fairness. Slack must be
   reported, and correlations measured rather than assumed positive.
8. FR means reject all applications (positive fraud decision), not route all
   to humans; its manuscript costs are consistent with this interpretation.
9. The main table says expected cost although the metric and protocol specify
   realised cost. Global optimality applies to estimated objective, not realised
   utility, so DeCCaF need not win every realised-cost comparison.
10. Group-sensitivity and ablation tables do not identify all scenario settings;
    generated reports must show explicit scenario keys.
11. Every supplied empirical number lacks a source artifact. The original
    manuscript must not be overwritten until verified experiments exist.
12. Missing citation metadata cannot be reconstructed reliably from citation
    keys alone; unresolved references must be flagged, not invented.
