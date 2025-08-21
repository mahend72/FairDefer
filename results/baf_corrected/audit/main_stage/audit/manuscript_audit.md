# Manuscript numerical audit

Source: `results/baf_corrected/audit/main_stage/audit/manuscript_before_results.tex` (SHA256 `474066e4ced49287e726289c74e8b1cbc2c941ad0bf65b02d8c6865e4254c26f`).

Every numeric token is inventoried in `all_numeric_tokens.csv`; unresolved tokens are not validated claims.
Main-table cost means are mapped in `main_claims.csv`. CI values, narrative claims, and other tables require
complete scenario-matched results before they can be certified. No match is inferred from numerical coincidence.

| Manuscript claim | Manuscript value | Generated value | Match? | Source artifact |
|---|---|---|---|---|
| main cost: ar=0.05, lambda=0.0114, FR | 0.96 | 0.934881816993792 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, OC | 0.96 | 0.9347439458809572 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, Random | 0.80 | 5.798198152339239 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, OvA | 0.84 | 0.9538248380731424 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, DeCCaF | 0.79 | 0.9497440306029256 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, FairDefer-0.02 | 0.80 | 0.9413114457693904 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.0114, FairDefer-0.05 | 0.79 | 0.9412239232154102 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, FR | 4.79 | 4.688819385660656 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, OC | 4.58 | 4.85588586747733 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, Random | 4.00 | 6.596795625577316 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, OvA | 3.63 | 3.38271795630964 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, DeCCaF | 3.40 | 2.9414489835288133 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, FairDefer-0.02 | 3.45 | 2.9625697188640743 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.057, FairDefer-0.05 | 3.41 | 2.9438816193995216 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, FR | 23.95 | 23.521496076968365 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, OC | 14.08 | 14.708082839638935 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, Random | 12.20 | 9.954474684648703 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, OvA | 11.13 | 6.642926773256356 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, DeCCaF | 10.20 | 5.4688656780838905 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, FairDefer-0.02 | 10.50 | 5.498935719769963 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.05, lambda=0.285, FairDefer-0.05 | 10.25 | 5.47929763998278 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, FR | 1.05 | 1.040902837184321 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, OC | 1.07 | 1.066401533866897 | MATCH_AT_PRINTED_PRECISION | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, Random | 0.87 | 2.901897259117917 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, OvA | 0.87 | 0.8225071179277167 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, DeCCaF | 0.74 | 0.7510590520566189 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, FairDefer-0.02 | 0.76 | 0.7451038799939544 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.0114, FairDefer-0.05 | 0.75 | 0.7447636401943365 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, FR | 5.27 | 5.211496008358413 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, OC | 4.01 | 4.170974300188192 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, Random | 3.50 | 3.649819649185325 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, OvA | 3.55 | 1.9986590049281063 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, DeCCaF | 3.19 | 1.6007994768877252 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, FairDefer-0.02 | 3.25 | 1.620624400939917 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.057, FairDefer-0.05 | 3.20 | 1.6118674261266408 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, FR | 26.36 | 26.11798114364258 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, OC | 6.93 | 7.444929999847933 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, Random | 6.00 | 7.019924052416088 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, OvA | 5.23 | 3.2292148885375784 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, DeCCaF | 4.85 | 2.6121445963156127 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, FairDefer-0.02 | 4.95 | 2.631980121961432 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |
| main cost: ar=0.15, lambda=0.285, FairDefer-0.05 | 4.87 | 2.627322159865486 | DISCREPANCY | results/baf_corrected/audit/main_stage/processed/summary.csv |

## Other empirical claims

The trade-off, group sensitivity, EO reliability, ablation and runtime tables,
and the prose/abstract/conclusion interpreting those values, are unsupported until their corresponding experiments run.
The manuscript does not identify a full scenario for every secondary table; those comparisons must not be forced.
The corrected BAF protocol is 0–3 upstream / 4–5 downstream / 6 validation / 7 test. See `data/processed/data_audit.json`.
