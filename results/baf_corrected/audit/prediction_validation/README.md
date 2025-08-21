# Frozen-prediction validation

Derived only from saved sealed-main assignments and model calibration records.
No fitting, recalibration, model prediction call, routing solve or experiment retry.
EO uses the frozen expected-positive-mass eligibility and denominator floor;
realised EO uses those same eligible groups. All excluded batches and group
positive counts/masses are retained. Correlations are per method and operating
regime, not pooled across regimes. No correlation CI was predefined.

Calibration uses ten equal-width bins. Group-wise whole-test and alerted-set
ECE/Brier were saved during final evaluation. Overall alerted-set values are
replayed from saved predictions. Overall whole-test Brier is reconstructed from
disjoint age-group Brier scores weighted by sample counts. Overall whole-test
ECE is unavailable: full-test per-case scores/bin statistics were not saved.
Group ECEs are not averaged, and test predictions are not regenerated.

Student-t 95% intervals use the existing confidence_interval function over all
25 predefined trials. These describe simulation/model variability on fixed BAF
examples, not independent-dataset sampling uncertainty. Repeated examples across
trials also limit interpretation of the descriptive EO correlations.

The main seal is checked before and after derivation. No main raw/aggregate/audit
file or manuscript is written. This report does not certify the unfinished full
study or authorize empirical manuscript replacement.
