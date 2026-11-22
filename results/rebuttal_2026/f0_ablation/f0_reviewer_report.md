# F0 ablation reviewer report (BAF)

**Status: BLOCKED: frozen test_inputs bundles unavailable**

The scientific BAF run was **not executed**. The frozen model inputs required for a
comparable ablation are not present in any local checkout, and the protocol forbids
retraining or reconstructing full worker-probability matrices from selected-worker columns.

## Missing artifacts

- `/mnt/c/Users/Kumar2_M/Github/FairDefer-f0/results/baf_corrected`: exists=True, frozen.json=True, bundles 0/150, receipts 0/150; e.g. `/mnt/c/Users/Kumar2_M/Github/FairDefer-f0/results/baf_corrected/models/t00_ar0.05_l0.0114_j25/test_inputs.joblib`
- `/mnt/c/Users/Kumar2_M/Github/FairDefer/results/baf_corrected`: exists=True, frozen.json=True, bundles 0/150, receipts 0/150; e.g. `/mnt/c/Users/Kumar2_M/Github/FairDefer/results/baf_corrected/models/t00_ar0.05_l0.0114_j25/test_inputs.joblib`
- `/mnt/c/Users/Kumar2_M/Github/FairDefer-eoboot/results/baf_corrected`: exists=True, frozen.json=True, bundles 0/150, receipts 0/150; e.g. `/mnt/c/Users/Kumar2_M/Github/FairDefer-eoboot/results/baf_corrected/models/t00_ar0.05_l0.0114_j25/test_inputs.joblib`

Required per scenario: `models/<t##_ar*_l*_j25>/test_inputs.joblib` and `evaluation_receipt.json` (150 scenarios = 25 trials x 6 regimes), plus `frozen.json`, under `results/baf_corrected/` (git-ignored, never committed).

No answers to the five research questions are given here because none can be verified from new runs. See `saved_evidence/` for what the sealed run alone can and cannot say.

## What the sealed run alone shows (read-only re-use of A, C, E; NOT the requested ablation)

A = sealed `main/DeCCaF`, C = sealed `ablation/Only Def`, E = sealed `main/FairDefer-0.02` (identical `Fairness` configs, same frozen bundles/seeds, 25 paired trials per regime). B, D and F were never solved, so **the primary E-vs-D comparison is not available**. E-C changes F0 and F2 together.

| comparison | metric | regimes with CI<0 | regimes with CI>0 | range of mean diff |
|---|---|---|---|---|
| C_F1 - A_DeCCaF | cost_per100 | 0/6 | 1/6 | -0.0085 to 0.0087 |
| C_F1 - A_DeCCaF | delta_eo | 4/6 | 0/6 | -0.0128 to 0.0007 |
| E_Full - A_DeCCaF | cost_per100 | 0/6 | 1/6 | -0.0084 to 0.0301 |
| E_Full - A_DeCCaF | delta_eo | 5/6 | 0/6 | -0.0417 to -0.0000 |
| E_Full - C_F1 | cost_per100 | 0/6 | 1/6 | 0.0000 to 0.0381 |
| E_Full - C_F1 | delta_eo | 4/6 | 0/6 | -0.0288 to 0.0000 |

Per-regime values: `saved_evidence/saved_evidence_paired.csv`. Cost is per 100 alerts. Paired CIs are descriptive over 25 trials, not guarantees.
