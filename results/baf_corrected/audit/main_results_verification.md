# Main-stage results verification



Main-stage evidence only. This report does not authorize manuscript replacement or final paper-wide conclusions.



## Completion



| planned | actual | completed | failed | duplicates | missing | unexpected | missing_keys | solver_batches | skipped_scenarios | infeasible_batches | infeasible_scenarios | timeout_by_runtime_rule_batches | timeout_by_runtime_rule_scenarios | termination_reason_unknown_batches | termination_reason_unknown_scenarios | nonoptimal_feasible_batches | nonoptimal_feasible_scenarios | slack_used_batches | slack_used_scenarios | continuous_violation_batches | continuous_violation_scenarios |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1200 | 1200 | 1200 | 0 | 0 | 0 | [] | [] | 10480 | 0 | 0 | 0 | 40 | 22 | 0 | 0 | 40 | 22 | 0 | 0 | 257 | 89 |

Counts overlap: a completed trial may contain a feasible timed-out solve. Missing and unexpected keys are listed in main_stage/completeness.json; all 1,200 identities are in completeness_matrix.csv.



## Manifest



Write-once main manifest: `results/baf_corrected/audit/main_results_manifest.json`; SHA256 `0836fe30f18d1e1731dc00c306cca4523c11fe9ed0652f049bab7845090c2d34`.

Linked timestamp/git/source/config/model references: main_results_provenance.json and its checksum. Hash verification is not filesystem write protection; no raw main files are written by this audit.



## Post-main tests



| tests | failures | errors | skipped | passed | valid |
|---|---|---|---|---|---|
| 84 | 0 | 0 | 0 | 84 | True |



## Alerting



Frozen month-6 selection-score threshold, not a month-7 quota; score >= threshold includes ties. All trial/regime values follow.

| trial | seed | alert_rate | lambda | experts | requested_alert_rate | realised_alert_rate | alerted_test_n | total_test_n | alerted_fraud_n | alerted_fraud_prevalence | threshold | threshold_rule | validation_threshold_replayed | source_artifact |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 754979668 | 0.05 | 0.0114 | 25 | 0.05 | 0.0424398 | 4110 | 96843 | 726 | 0.176642 | 0.0611917 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t00_ar0.05_l0.0114_j25/test_inputs.joblib |
| 0 | 754979668 | 0.05 | 0.057 | 25 | 0.05 | 0.0431833 | 4182 | 96843 | 736 | 0.175992 | 0.0594669 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t00_ar0.05_l0.057_j25/test_inputs.joblib |
| 0 | 754979668 | 0.05 | 0.285 | 25 | 0.05 | 0.042729 | 4138 | 96843 | 726 | 0.175447 | 0.0538661 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t00_ar0.05_l0.285_j25/test_inputs.joblib |
| 0 | 754979668 | 0.15 | 0.0114 | 25 | 0.15 | 0.125915 | 12194 | 96843 | 1053 | 0.0863539 | 0.0190692 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t00_ar0.15_l0.0114_j25/test_inputs.joblib |
| 0 | 754979668 | 0.15 | 0.057 | 25 | 0.15 | 0.12859 | 12453 | 96843 | 1058 | 0.0849594 | 0.0179299 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t00_ar0.15_l0.057_j25/test_inputs.joblib |
| 0 | 754979668 | 0.15 | 0.285 | 25 | 0.15 | 0.128837 | 12477 | 96843 | 1059 | 0.0848762 | 0.0176224 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t00_ar0.15_l0.285_j25/test_inputs.joblib |
| 1 | 1525640088 | 0.05 | 0.0114 | 25 | 0.05 | 0.0436583 | 4228 | 96843 | 732 | 0.173132 | 0.0624466 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t01_ar0.05_l0.0114_j25/test_inputs.joblib |
| 1 | 1525640088 | 0.05 | 0.057 | 25 | 0.05 | 0.0433898 | 4202 | 96843 | 733 | 0.174441 | 0.059789 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t01_ar0.05_l0.057_j25/test_inputs.joblib |
| 1 | 1525640088 | 0.05 | 0.285 | 25 | 0.05 | 0.0423469 | 4101 | 96843 | 719 | 0.175323 | 0.055085 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t01_ar0.05_l0.285_j25/test_inputs.joblib |
| 1 | 1525640088 | 0.15 | 0.0114 | 25 | 0.15 | 0.129364 | 12528 | 96843 | 1058 | 0.0844508 | 0.0200497 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t01_ar0.15_l0.0114_j25/test_inputs.joblib |
| 1 | 1525640088 | 0.15 | 0.057 | 25 | 0.15 | 0.129632 | 12554 | 96843 | 1063 | 0.0846742 | 0.0188976 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t01_ar0.15_l0.057_j25/test_inputs.joblib |
| 1 | 1525640088 | 0.15 | 0.285 | 25 | 0.15 | 0.127041 | 12303 | 96843 | 1044 | 0.0848574 | 0.0181397 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t01_ar0.15_l0.285_j25/test_inputs.joblib |
| 2 | 1099200888 | 0.05 | 0.0114 | 25 | 0.05 | 0.0378035 | 3661 | 96843 | 683 | 0.186561 | 0.0612897 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t02_ar0.05_l0.0114_j25/test_inputs.joblib |
| 2 | 1099200888 | 0.05 | 0.057 | 25 | 0.05 | 0.0438029 | 4242 | 96843 | 727 | 0.171381 | 0.0571249 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t02_ar0.05_l0.057_j25/test_inputs.joblib |
| 2 | 1099200888 | 0.05 | 0.285 | 25 | 0.05 | 0.0423882 | 4105 | 96843 | 722 | 0.175883 | 0.0515993 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t02_ar0.05_l0.285_j25/test_inputs.joblib |
| 2 | 1099200888 | 0.15 | 0.0114 | 25 | 0.15 | 0.119317 | 11555 | 96843 | 1032 | 0.089312 | 0.0187621 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t02_ar0.15_l0.0114_j25/test_inputs.joblib |
| 2 | 1099200888 | 0.15 | 0.057 | 25 | 0.15 | 0.130046 | 12594 | 96843 | 1063 | 0.0844053 | 0.0176391 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t02_ar0.15_l0.057_j25/test_inputs.joblib |
| 2 | 1099200888 | 0.15 | 0.285 | 25 | 0.15 | 0.128404 | 12435 | 96843 | 1049 | 0.0843587 | 0.0171497 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t02_ar0.15_l0.285_j25/test_inputs.joblib |
| 3 | 474013405 | 0.05 | 0.0114 | 25 | 0.05 | 0.0422127 | 4088 | 96843 | 730 | 0.178571 | 0.059698 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t03_ar0.05_l0.0114_j25/test_inputs.joblib |
| 3 | 474013405 | 0.05 | 0.057 | 25 | 0.05 | 0.0398377 | 3858 | 96843 | 698 | 0.180923 | 0.0573079 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t03_ar0.05_l0.057_j25/test_inputs.joblib |
| 3 | 474013405 | 0.05 | 0.285 | 25 | 0.05 | 0.0440404 | 4265 | 96843 | 745 | 0.174678 | 0.0534933 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t03_ar0.05_l0.285_j25/test_inputs.joblib |
| 3 | 474013405 | 0.15 | 0.0114 | 25 | 0.15 | 0.128662 | 12460 | 96843 | 1052 | 0.0844302 | 0.0183488 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t03_ar0.15_l0.0114_j25/test_inputs.joblib |
| 3 | 474013405 | 0.15 | 0.057 | 25 | 0.15 | 0.125595 | 12163 | 96843 | 1052 | 0.0864918 | 0.0174087 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t03_ar0.15_l0.057_j25/test_inputs.joblib |
| 3 | 474013405 | 0.15 | 0.285 | 25 | 0.15 | 0.134382 | 13014 | 96843 | 1072 | 0.0823728 | 0.0169945 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t03_ar0.15_l0.285_j25/test_inputs.joblib |
| 4 | 1809106185 | 0.05 | 0.0114 | 25 | 0.05 | 0.0410148 | 3972 | 96843 | 720 | 0.181269 | 0.0568443 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t04_ar0.05_l0.0114_j25/test_inputs.joblib |
| 4 | 1809106185 | 0.05 | 0.057 | 25 | 0.05 | 0.0425224 | 4118 | 96843 | 723 | 0.175571 | 0.0547039 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t04_ar0.05_l0.057_j25/test_inputs.joblib |
| 4 | 1809106185 | 0.05 | 0.285 | 25 | 0.05 | 0.0436996 | 4232 | 96843 | 733 | 0.173204 | 0.0510717 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t04_ar0.05_l0.285_j25/test_inputs.joblib |
| 4 | 1809106185 | 0.15 | 0.0114 | 25 | 0.15 | 0.124944 | 12100 | 96843 | 1053 | 0.0870248 | 0.0187577 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t04_ar0.15_l0.0114_j25/test_inputs.joblib |
| 4 | 1809106185 | 0.15 | 0.057 | 25 | 0.15 | 0.128073 | 12403 | 96843 | 1056 | 0.0851407 | 0.0176895 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t04_ar0.15_l0.057_j25/test_inputs.joblib |
| 4 | 1809106185 | 0.15 | 0.285 | 25 | 0.15 | 0.129581 | 12549 | 96843 | 1059 | 0.0843892 | 0.0171562 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t04_ar0.15_l0.285_j25/test_inputs.joblib |
| 5 | 1830260639 | 0.05 | 0.0114 | 25 | 0.05 | 0.043173 | 4181 | 96843 | 728 | 0.174121 | 0.059103 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t05_ar0.05_l0.0114_j25/test_inputs.joblib |
| 5 | 1830260639 | 0.05 | 0.057 | 25 | 0.05 | 0.0413659 | 4006 | 96843 | 716 | 0.178732 | 0.0567443 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t05_ar0.05_l0.057_j25/test_inputs.joblib |
| 5 | 1830260639 | 0.05 | 0.285 | 25 | 0.05 | 0.0421507 | 4082 | 96843 | 723 | 0.177119 | 0.0543474 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t05_ar0.05_l0.285_j25/test_inputs.joblib |
| 5 | 1830260639 | 0.15 | 0.0114 | 25 | 0.15 | 0.129199 | 12512 | 96843 | 1050 | 0.0839194 | 0.0184799 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t05_ar0.15_l0.0114_j25/test_inputs.joblib |
| 5 | 1830260639 | 0.15 | 0.057 | 25 | 0.15 | 0.124748 | 12081 | 96843 | 1042 | 0.0862511 | 0.0174995 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t05_ar0.15_l0.057_j25/test_inputs.joblib |
| 5 | 1830260639 | 0.15 | 0.285 | 25 | 0.15 | 0.130975 | 12684 | 96843 | 1052 | 0.0829391 | 0.0166561 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t05_ar0.15_l0.285_j25/test_inputs.joblib |
| 6 | 1963198675 | 0.05 | 0.0114 | 25 | 0.05 | 0.0424192 | 4108 | 96843 | 724 | 0.176241 | 0.0602803 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t06_ar0.05_l0.0114_j25/test_inputs.joblib |
| 6 | 1963198675 | 0.05 | 0.057 | 25 | 0.05 | 0.0441952 | 4280 | 96843 | 744 | 0.173832 | 0.0563716 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t06_ar0.05_l0.057_j25/test_inputs.joblib |
| 6 | 1963198675 | 0.05 | 0.285 | 25 | 0.05 | 0.0424088 | 4107 | 96843 | 726 | 0.176771 | 0.0524821 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t06_ar0.05_l0.285_j25/test_inputs.joblib |
| 6 | 1963198675 | 0.15 | 0.0114 | 25 | 0.15 | 0.125977 | 12200 | 96843 | 1050 | 0.0860656 | 0.0190726 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t06_ar0.15_l0.0114_j25/test_inputs.joblib |
| 6 | 1963198675 | 0.15 | 0.057 | 25 | 0.15 | 0.132926 | 12873 | 96843 | 1058 | 0.0821875 | 0.0174197 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t06_ar0.15_l0.057_j25/test_inputs.joblib |
| 6 | 1963198675 | 0.15 | 0.285 | 25 | 0.15 | 0.127319 | 12330 | 96843 | 1038 | 0.0841849 | 0.0170354 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t06_ar0.15_l0.285_j25/test_inputs.joblib |
| 7 | 1282977820 | 0.05 | 0.0114 | 25 | 0.05 | 0.0398273 | 3857 | 96843 | 700 | 0.181488 | 0.064048 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t07_ar0.05_l0.0114_j25/test_inputs.joblib |
| 7 | 1282977820 | 0.05 | 0.057 | 25 | 0.05 | 0.0424605 | 4112 | 96843 | 724 | 0.17607 | 0.0594506 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t07_ar0.05_l0.057_j25/test_inputs.joblib |
| 7 | 1282977820 | 0.05 | 0.285 | 25 | 0.05 | 0.0432556 | 4189 | 96843 | 725 | 0.173072 | 0.053096 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t07_ar0.05_l0.285_j25/test_inputs.joblib |
| 7 | 1282977820 | 0.15 | 0.0114 | 25 | 0.15 | 0.120659 | 11685 | 96843 | 1032 | 0.0883184 | 0.0201621 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t07_ar0.15_l0.0114_j25/test_inputs.joblib |
| 7 | 1282977820 | 0.15 | 0.057 | 25 | 0.15 | 0.127495 | 12347 | 96843 | 1049 | 0.0849599 | 0.0183932 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t07_ar0.15_l0.057_j25/test_inputs.joblib |
| 7 | 1282977820 | 0.15 | 0.285 | 25 | 0.15 | 0.129653 | 12556 | 96843 | 1046 | 0.0833068 | 0.017466 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t07_ar0.15_l0.285_j25/test_inputs.joblib |
| 8 | 1009950603 | 0.05 | 0.0114 | 25 | 0.05 | 0.0419648 | 4064 | 96843 | 726 | 0.178642 | 0.0643519 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t08_ar0.05_l0.0114_j25/test_inputs.joblib |
| 8 | 1009950603 | 0.05 | 0.057 | 25 | 0.05 | 0.0423262 | 4099 | 96843 | 712 | 0.173701 | 0.0599219 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t08_ar0.05_l0.057_j25/test_inputs.joblib |
| 8 | 1009950603 | 0.05 | 0.285 | 25 | 0.05 | 0.0395589 | 3831 | 96843 | 698 | 0.182198 | 0.0546723 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t08_ar0.05_l0.285_j25/test_inputs.joblib |
| 8 | 1009950603 | 0.15 | 0.0114 | 25 | 0.15 | 0.126049 | 12207 | 96843 | 1045 | 0.0856066 | 0.0195163 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t08_ar0.15_l0.0114_j25/test_inputs.joblib |
| 8 | 1009950603 | 0.15 | 0.057 | 25 | 0.15 | 0.128538 | 12448 | 96843 | 1045 | 0.0839492 | 0.0180398 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t08_ar0.15_l0.057_j25/test_inputs.joblib |
| 8 | 1009950603 | 0.15 | 0.285 | 25 | 0.15 | 0.122766 | 11889 | 96843 | 1038 | 0.0873076 | 0.0172674 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t08_ar0.15_l0.285_j25/test_inputs.joblib |
| 9 | 823008364 | 0.05 | 0.0114 | 25 | 0.05 | 0.0396725 | 3842 | 96843 | 705 | 0.183498 | 0.0578153 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t09_ar0.05_l0.0114_j25/test_inputs.joblib |
| 9 | 823008364 | 0.05 | 0.057 | 25 | 0.05 | 0.0425741 | 4123 | 96843 | 732 | 0.177541 | 0.0550434 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t09_ar0.05_l0.057_j25/test_inputs.joblib |
| 9 | 823008364 | 0.05 | 0.285 | 25 | 0.05 | 0.0448768 | 4346 | 96843 | 743 | 0.170962 | 0.0507726 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t09_ar0.05_l0.285_j25/test_inputs.joblib |
| 9 | 823008364 | 0.15 | 0.0114 | 25 | 0.15 | 0.121919 | 11807 | 96843 | 1031 | 0.0873211 | 0.0186337 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t09_ar0.15_l0.0114_j25/test_inputs.joblib |
| 9 | 823008364 | 0.15 | 0.057 | 25 | 0.15 | 0.127288 | 12327 | 96843 | 1050 | 0.0851789 | 0.0176183 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t09_ar0.15_l0.057_j25/test_inputs.joblib |
| 9 | 823008364 | 0.15 | 0.285 | 25 | 0.15 | 0.133536 | 12932 | 96843 | 1069 | 0.0826632 | 0.0169106 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t09_ar0.15_l0.285_j25/test_inputs.joblib |
| 10 | 632214293 | 0.05 | 0.0114 | 25 | 0.05 | 0.0417686 | 4045 | 96843 | 717 | 0.177256 | 0.0591744 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t10_ar0.05_l0.0114_j25/test_inputs.joblib |
| 10 | 632214293 | 0.05 | 0.057 | 25 | 0.05 | 0.0409116 | 3962 | 96843 | 708 | 0.178698 | 0.0557376 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t10_ar0.05_l0.057_j25/test_inputs.joblib |
| 10 | 632214293 | 0.05 | 0.285 | 25 | 0.05 | 0.0434724 | 4210 | 96843 | 736 | 0.174822 | 0.0530337 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t10_ar0.05_l0.285_j25/test_inputs.joblib |
| 10 | 632214293 | 0.15 | 0.0114 | 25 | 0.15 | 0.126029 | 12205 | 96843 | 1060 | 0.0868497 | 0.0186925 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t10_ar0.15_l0.0114_j25/test_inputs.joblib |
| 10 | 632214293 | 0.15 | 0.057 | 25 | 0.15 | 0.123788 | 11988 | 96843 | 1055 | 0.0880047 | 0.017669 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t10_ar0.15_l0.057_j25/test_inputs.joblib |
| 10 | 632214293 | 0.15 | 0.285 | 25 | 0.15 | 0.129994 | 12589 | 96843 | 1044 | 0.0829295 | 0.0167693 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t10_ar0.15_l0.285_j25/test_inputs.joblib |
| 11 | 54522918 | 0.05 | 0.0114 | 25 | 0.05 | 0.0414692 | 4016 | 96843 | 708 | 0.176295 | 0.0586533 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t11_ar0.05_l0.0114_j25/test_inputs.joblib |
| 11 | 54522918 | 0.05 | 0.057 | 25 | 0.05 | 0.041748 | 4043 | 96843 | 723 | 0.178828 | 0.0542661 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t11_ar0.05_l0.057_j25/test_inputs.joblib |
| 11 | 54522918 | 0.05 | 0.285 | 25 | 0.05 | 0.0439887 | 4260 | 96843 | 737 | 0.173005 | 0.050428 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t11_ar0.05_l0.285_j25/test_inputs.joblib |
| 11 | 54522918 | 0.15 | 0.0114 | 25 | 0.15 | 0.126473 | 12248 | 96843 | 1055 | 0.0861365 | 0.0190777 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t11_ar0.15_l0.0114_j25/test_inputs.joblib |
| 11 | 54522918 | 0.15 | 0.057 | 25 | 0.15 | 0.124934 | 12099 | 96843 | 1038 | 0.0857922 | 0.0180626 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t11_ar0.15_l0.057_j25/test_inputs.joblib |
| 11 | 54522918 | 0.15 | 0.285 | 25 | 0.15 | 0.131068 | 12693 | 96843 | 1063 | 0.0837469 | 0.0173273 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t11_ar0.15_l0.285_j25/test_inputs.joblib |
| 12 | 1736143022 | 0.05 | 0.0114 | 25 | 0.05 | 0.0427909 | 4144 | 96843 | 725 | 0.174952 | 0.0604988 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t12_ar0.05_l0.0114_j25/test_inputs.joblib |
| 12 | 1736143022 | 0.05 | 0.057 | 25 | 0.05 | 0.0392181 | 3798 | 96843 | 685 | 0.180358 | 0.0560437 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t12_ar0.05_l0.057_j25/test_inputs.joblib |
| 12 | 1736143022 | 0.05 | 0.285 | 25 | 0.05 | 0.0444844 | 4308 | 96843 | 745 | 0.172934 | 0.0530753 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t12_ar0.05_l0.285_j25/test_inputs.joblib |
| 12 | 1736143022 | 0.15 | 0.0114 | 25 | 0.15 | 0.128755 | 12469 | 96843 | 1056 | 0.08469 | 0.0198247 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t12_ar0.15_l0.0114_j25/test_inputs.joblib |
| 12 | 1736143022 | 0.15 | 0.057 | 25 | 0.15 | 0.11879 | 11504 | 96843 | 1026 | 0.0891864 | 0.0188584 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t12_ar0.15_l0.057_j25/test_inputs.joblib |
| 12 | 1736143022 | 0.15 | 0.285 | 25 | 0.15 | 0.130944 | 12681 | 96843 | 1053 | 0.0830376 | 0.018491 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t12_ar0.15_l0.285_j25/test_inputs.joblib |
| 13 | 1970528507 | 0.05 | 0.0114 | 25 | 0.05 | 0.0399409 | 3868 | 96843 | 703 | 0.181748 | 0.0576878 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t13_ar0.05_l0.0114_j25/test_inputs.joblib |
| 13 | 1970528507 | 0.05 | 0.057 | 25 | 0.05 | 0.0386605 | 3744 | 96843 | 684 | 0.182692 | 0.0557152 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t13_ar0.05_l0.057_j25/test_inputs.joblib |
| 13 | 1970528507 | 0.05 | 0.285 | 25 | 0.05 | 0.0436686 | 4229 | 96843 | 732 | 0.173091 | 0.0516103 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t13_ar0.05_l0.285_j25/test_inputs.joblib |
| 13 | 1970528507 | 0.15 | 0.0114 | 25 | 0.15 | 0.12289 | 11901 | 96843 | 1040 | 0.0873876 | 0.0191083 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t13_ar0.15_l0.0114_j25/test_inputs.joblib |
| 13 | 1970528507 | 0.15 | 0.057 | 25 | 0.15 | 0.121537 | 11770 | 96843 | 1037 | 0.0881054 | 0.0180596 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t13_ar0.15_l0.057_j25/test_inputs.joblib |
| 13 | 1970528507 | 0.15 | 0.285 | 25 | 0.15 | 0.131915 | 12775 | 96843 | 1055 | 0.0825832 | 0.0175852 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t13_ar0.15_l0.285_j25/test_inputs.joblib |
| 14 | 2131150175 | 0.05 | 0.0114 | 25 | 0.05 | 0.0412627 | 3996 | 96843 | 711 | 0.177928 | 0.0632734 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t14_ar0.05_l0.0114_j25/test_inputs.joblib |
| 14 | 2131150175 | 0.05 | 0.057 | 25 | 0.05 | 0.0409426 | 3965 | 96843 | 700 | 0.176545 | 0.0588381 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t14_ar0.05_l0.057_j25/test_inputs.joblib |
| 14 | 2131150175 | 0.05 | 0.285 | 25 | 0.05 | 0.0413453 | 4004 | 96843 | 726 | 0.181319 | 0.055523 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t14_ar0.05_l0.285_j25/test_inputs.joblib |
| 14 | 2131150175 | 0.15 | 0.0114 | 25 | 0.15 | 0.124996 | 12105 | 96843 | 1045 | 0.086328 | 0.0204947 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t14_ar0.15_l0.0114_j25/test_inputs.joblib |
| 14 | 2131150175 | 0.15 | 0.057 | 25 | 0.15 | 0.127361 | 12334 | 96843 | 1050 | 0.0851305 | 0.0187427 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t14_ar0.15_l0.057_j25/test_inputs.joblib |
| 14 | 2131150175 | 0.15 | 0.285 | 25 | 0.15 | 0.125791 | 12182 | 96843 | 1029 | 0.0844689 | 0.0180037 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t14_ar0.15_l0.285_j25/test_inputs.joblib |
| 15 | 670393077 | 0.05 | 0.0114 | 25 | 0.05 | 0.037566 | 3638 | 96843 | 682 | 0.187466 | 0.0601853 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t15_ar0.05_l0.0114_j25/test_inputs.joblib |
| 15 | 670393077 | 0.05 | 0.057 | 25 | 0.05 | 0.0396518 | 3840 | 96843 | 708 | 0.184375 | 0.0576126 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t15_ar0.05_l0.057_j25/test_inputs.joblib |
| 15 | 670393077 | 0.05 | 0.285 | 25 | 0.05 | 0.0447942 | 4338 | 96843 | 746 | 0.171969 | 0.0551644 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t15_ar0.05_l0.285_j25/test_inputs.joblib |
| 15 | 670393077 | 0.15 | 0.0114 | 25 | 0.15 | 0.11625 | 11258 | 96843 | 1022 | 0.0907799 | 0.0192269 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t15_ar0.15_l0.0114_j25/test_inputs.joblib |
| 15 | 670393077 | 0.15 | 0.057 | 25 | 0.15 | 0.122218 | 11836 | 96843 | 1046 | 0.0883745 | 0.0181658 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t15_ar0.15_l0.057_j25/test_inputs.joblib |
| 15 | 670393077 | 0.15 | 0.285 | 25 | 0.15 | 0.133443 | 12923 | 96843 | 1065 | 0.0824112 | 0.0174159 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t15_ar0.15_l0.285_j25/test_inputs.joblib |
| 16 | 309466166 | 0.05 | 0.0114 | 25 | 0.05 | 0.0392181 | 3798 | 96843 | 698 | 0.183781 | 0.0628175 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t16_ar0.05_l0.0114_j25/test_inputs.joblib |
| 16 | 309466166 | 0.05 | 0.057 | 25 | 0.05 | 0.0429768 | 4162 | 96843 | 725 | 0.174195 | 0.0598217 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t16_ar0.05_l0.057_j25/test_inputs.joblib |
| 16 | 309466166 | 0.05 | 0.285 | 25 | 0.05 | 0.0429148 | 4156 | 96843 | 737 | 0.177334 | 0.0553718 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t16_ar0.05_l0.285_j25/test_inputs.joblib |
| 16 | 309466166 | 0.15 | 0.0114 | 25 | 0.15 | 0.120659 | 11685 | 96843 | 1038 | 0.0888318 | 0.0204273 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t16_ar0.15_l0.0114_j25/test_inputs.joblib |
| 16 | 309466166 | 0.15 | 0.057 | 25 | 0.15 | 0.127887 | 12385 | 96843 | 1059 | 0.0855067 | 0.01922 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t16_ar0.15_l0.057_j25/test_inputs.joblib |
| 16 | 309466166 | 0.15 | 0.285 | 25 | 0.15 | 0.128683 | 12462 | 96843 | 1053 | 0.0844969 | 0.0186753 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t16_ar0.15_l0.285_j25/test_inputs.joblib |
| 17 | 1273751287 | 0.05 | 0.0114 | 25 | 0.05 | 0.0411388 | 3984 | 96843 | 705 | 0.176958 | 0.0617906 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t17_ar0.05_l0.0114_j25/test_inputs.joblib |
| 17 | 1273751287 | 0.05 | 0.057 | 25 | 0.05 | 0.0425328 | 4119 | 96843 | 715 | 0.173586 | 0.057538 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t17_ar0.05_l0.057_j25/test_inputs.joblib |
| 17 | 1273751287 | 0.05 | 0.285 | 25 | 0.05 | 0.0420061 | 4068 | 96843 | 725 | 0.17822 | 0.051506 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t17_ar0.05_l0.285_j25/test_inputs.joblib |
| 17 | 1273751287 | 0.15 | 0.0114 | 25 | 0.15 | 0.123974 | 12006 | 96843 | 1049 | 0.087373 | 0.0195245 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t17_ar0.15_l0.0114_j25/test_inputs.joblib |
| 17 | 1273751287 | 0.15 | 0.057 | 25 | 0.15 | 0.128538 | 12448 | 96843 | 1049 | 0.0842706 | 0.0182284 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t17_ar0.15_l0.057_j25/test_inputs.joblib |
| 17 | 1273751287 | 0.15 | 0.285 | 25 | 0.15 | 0.128259 | 12421 | 96843 | 1052 | 0.0846953 | 0.017481 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t17_ar0.15_l0.285_j25/test_inputs.joblib |
| 18 | 181445148 | 0.05 | 0.0114 | 25 | 0.05 | 0.0389083 | 3768 | 96843 | 690 | 0.183121 | 0.0583042 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t18_ar0.05_l0.0114_j25/test_inputs.joblib |
| 18 | 181445148 | 0.05 | 0.057 | 25 | 0.05 | 0.0400752 | 3881 | 96843 | 703 | 0.181139 | 0.05574 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t18_ar0.05_l0.057_j25/test_inputs.joblib |
| 18 | 181445148 | 0.05 | 0.285 | 25 | 0.05 | 0.0419545 | 4063 | 96843 | 719 | 0.176963 | 0.0512246 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t18_ar0.05_l0.285_j25/test_inputs.joblib |
| 18 | 181445148 | 0.15 | 0.0114 | 25 | 0.15 | 0.120432 | 11663 | 96843 | 1032 | 0.088485 | 0.0189871 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t18_ar0.15_l0.0114_j25/test_inputs.joblib |
| 18 | 181445148 | 0.15 | 0.057 | 25 | 0.15 | 0.124686 | 12075 | 96843 | 1048 | 0.0867909 | 0.0179478 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t18_ar0.15_l0.057_j25/test_inputs.joblib |
| 18 | 181445148 | 0.15 | 0.285 | 25 | 0.15 | 0.126566 | 12257 | 96843 | 1044 | 0.0851758 | 0.0172101 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t18_ar0.15_l0.285_j25/test_inputs.joblib |
| 19 | 1118312706 | 0.05 | 0.0114 | 25 | 0.05 | 0.0412214 | 3992 | 96843 | 716 | 0.179359 | 0.0611857 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t19_ar0.05_l0.0114_j25/test_inputs.joblib |
| 19 | 1118312706 | 0.05 | 0.057 | 25 | 0.05 | 0.0430387 | 4168 | 96843 | 729 | 0.174904 | 0.0563251 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t19_ar0.05_l0.057_j25/test_inputs.joblib |
| 19 | 1118312706 | 0.05 | 0.285 | 25 | 0.05 | 0.04498 | 4356 | 96843 | 747 | 0.171488 | 0.0515925 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t19_ar0.05_l0.285_j25/test_inputs.joblib |
| 19 | 1118312706 | 0.15 | 0.0114 | 25 | 0.15 | 0.125802 | 12183 | 96843 | 1045 | 0.0857753 | 0.0187741 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t19_ar0.15_l0.0114_j25/test_inputs.joblib |
| 19 | 1118312706 | 0.15 | 0.057 | 25 | 0.15 | 0.129746 | 12565 | 96843 | 1049 | 0.0834859 | 0.0173648 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t19_ar0.15_l0.057_j25/test_inputs.joblib |
| 19 | 1118312706 | 0.15 | 0.285 | 25 | 0.15 | 0.137439 | 13310 | 96843 | 1074 | 0.0806912 | 0.0169548 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t19_ar0.15_l0.285_j25/test_inputs.joblib |
| 20 | 1373080653 | 0.05 | 0.0114 | 25 | 0.05 | 0.0402301 | 3896 | 96843 | 706 | 0.181211 | 0.0580548 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t20_ar0.05_l0.0114_j25/test_inputs.joblib |
| 20 | 1373080653 | 0.05 | 0.057 | 25 | 0.05 | 0.0424295 | 4109 | 96843 | 726 | 0.176685 | 0.0545451 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t20_ar0.05_l0.057_j25/test_inputs.joblib |
| 20 | 1373080653 | 0.05 | 0.285 | 25 | 0.05 | 0.0453931 | 4396 | 96843 | 742 | 0.16879 | 0.0503721 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t20_ar0.05_l0.285_j25/test_inputs.joblib |
| 20 | 1373080653 | 0.15 | 0.0114 | 25 | 0.15 | 0.122745 | 11887 | 96843 | 1035 | 0.0870699 | 0.0183453 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t20_ar0.15_l0.0114_j25/test_inputs.joblib |
| 20 | 1373080653 | 0.15 | 0.057 | 25 | 0.15 | 0.128238 | 12419 | 96843 | 1054 | 0.08487 | 0.0170753 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t20_ar0.15_l0.057_j25/test_inputs.joblib |
| 20 | 1373080653 | 0.15 | 0.285 | 25 | 0.15 | 0.133474 | 12926 | 96843 | 1067 | 0.0825468 | 0.016613 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t20_ar0.15_l0.285_j25/test_inputs.joblib |
| 21 | 1678115325 | 0.05 | 0.0114 | 25 | 0.05 | 0.0377002 | 3651 | 96843 | 678 | 0.185703 | 0.0585879 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t21_ar0.05_l0.0114_j25/test_inputs.joblib |
| 21 | 1678115325 | 0.05 | 0.057 | 25 | 0.05 | 0.0403436 | 3907 | 96843 | 704 | 0.180189 | 0.0560784 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t21_ar0.05_l0.057_j25/test_inputs.joblib |
| 21 | 1678115325 | 0.05 | 0.285 | 25 | 0.05 | 0.0436376 | 4226 | 96843 | 728 | 0.172267 | 0.0515977 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t21_ar0.05_l0.285_j25/test_inputs.joblib |
| 21 | 1678115325 | 0.15 | 0.0114 | 25 | 0.15 | 0.116601 | 11292 | 96843 | 1014 | 0.0897981 | 0.0191664 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t21_ar0.15_l0.0114_j25/test_inputs.joblib |
| 21 | 1678115325 | 0.15 | 0.057 | 25 | 0.15 | 0.123705 | 11980 | 96843 | 1049 | 0.0875626 | 0.0179745 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t21_ar0.15_l0.057_j25/test_inputs.joblib |
| 21 | 1678115325 | 0.15 | 0.285 | 25 | 0.15 | 0.132255 | 12808 | 96843 | 1066 | 0.0832292 | 0.0173216 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t21_ar0.15_l0.285_j25/test_inputs.joblib |
| 22 | 2145752411 | 0.05 | 0.0114 | 25 | 0.05 | 0.0410665 | 3977 | 96843 | 718 | 0.180538 | 0.0584599 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t22_ar0.05_l0.0114_j25/test_inputs.joblib |
| 22 | 2145752411 | 0.05 | 0.057 | 25 | 0.05 | 0.0397964 | 3854 | 96843 | 709 | 0.183965 | 0.0552755 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t22_ar0.05_l0.057_j25/test_inputs.joblib |
| 22 | 2145752411 | 0.05 | 0.285 | 25 | 0.05 | 0.0446496 | 4324 | 96843 | 752 | 0.173913 | 0.054049 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t22_ar0.05_l0.285_j25/test_inputs.joblib |
| 22 | 2145752411 | 0.15 | 0.0114 | 25 | 0.15 | 0.125678 | 12171 | 96843 | 1046 | 0.085942 | 0.0189945 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t22_ar0.15_l0.0114_j25/test_inputs.joblib |
| 22 | 2145752411 | 0.15 | 0.057 | 25 | 0.15 | 0.122559 | 11869 | 96843 | 1033 | 0.0870334 | 0.0181439 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t22_ar0.15_l0.057_j25/test_inputs.joblib |
| 22 | 2145752411 | 0.15 | 0.285 | 25 | 0.15 | 0.134527 | 13028 | 96843 | 1056 | 0.0810562 | 0.0173722 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t22_ar0.15_l0.285_j25/test_inputs.joblib |
| 23 | 807879972 | 0.05 | 0.0114 | 25 | 0.05 | 0.0409116 | 3962 | 96843 | 721 | 0.181979 | 0.0632506 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t23_ar0.05_l0.0114_j25/test_inputs.joblib |
| 23 | 807879972 | 0.05 | 0.057 | 25 | 0.05 | 0.0434105 | 4204 | 96843 | 726 | 0.172693 | 0.0600645 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t23_ar0.05_l0.057_j25/test_inputs.joblib |
| 23 | 807879972 | 0.05 | 0.285 | 25 | 0.05 | 0.0445567 | 4315 | 96843 | 732 | 0.169641 | 0.0554219 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t23_ar0.05_l0.285_j25/test_inputs.joblib |
| 23 | 807879972 | 0.15 | 0.0114 | 25 | 0.15 | 0.124511 | 12058 | 96843 | 1044 | 0.0865815 | 0.0201964 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t23_ar0.15_l0.0114_j25/test_inputs.joblib |
| 23 | 807879972 | 0.15 | 0.057 | 25 | 0.15 | 0.129849 | 12575 | 96843 | 1060 | 0.0842942 | 0.0192276 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t23_ar0.15_l0.057_j25/test_inputs.joblib |
| 23 | 807879972 | 0.15 | 0.285 | 25 | 0.15 | 0.135498 | 13122 | 96843 | 1072 | 0.0816949 | 0.0186166 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t23_ar0.15_l0.285_j25/test_inputs.joblib |
| 24 | 18642912 | 0.05 | 0.0114 | 25 | 0.05 | 0.0407877 | 3950 | 96843 | 710 | 0.179747 | 0.0644118 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t24_ar0.05_l0.0114_j25/test_inputs.joblib |
| 24 | 18642912 | 0.05 | 0.057 | 25 | 0.05 | 0.0421817 | 4085 | 96843 | 727 | 0.177968 | 0.0591559 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t24_ar0.05_l0.057_j25/test_inputs.joblib |
| 24 | 18642912 | 0.05 | 0.285 | 25 | 0.05 | 0.0401475 | 3888 | 96843 | 687 | 0.176698 | 0.0547208 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t24_ar0.05_l0.285_j25/test_inputs.joblib |
| 24 | 18642912 | 0.15 | 0.0114 | 25 | 0.15 | 0.121898 | 11805 | 96843 | 1043 | 0.0883524 | 0.0203541 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t24_ar0.15_l0.0114_j25/test_inputs.joblib |
| 24 | 18642912 | 0.15 | 0.057 | 25 | 0.15 | 0.126018 | 12204 | 96843 | 1049 | 0.0859554 | 0.0184465 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t24_ar0.15_l0.057_j25/test_inputs.joblib |
| 24 | 18642912 | 0.15 | 0.285 | 25 | 0.15 | 0.1248 | 12086 | 96843 | 1033 | 0.0854708 | 0.0180225 | month-6 selection score quantile(1-ar, method=higher); score>=threshold | True | results/baf_corrected/models/t24_ar0.15_l0.285_j25/test_inputs.joblib |



## Pairing integrity



Inputs verified: True; paired groups: 150. Full signatures, model/expert-observation/bundle hashes and replay checks: main_stage/audit/pairing_verification.json and paired_input_fingerprints.csv.



## Solver status



| routing_solves | non_solver_baseline_batches | optimal | feasible_not_proven_optimal | infeasible | failed_no_incumbent | timeouts_by_runtime_rule | termination_reason_unknown | runtime_median | runtime_p95 | gap_observed | gap_missing | gap_median | gap_p95 | gap_max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 5240 | 5240 | 5200 | 40 | 0 | 0 | 40 | 0 | 25.991 | 91.3259 | 5240 | 0 | 0 | 0 | 0.255739 |

Timeout counts use FEASIBLE/UNKNOWN and runtime >= the frozen limit. Other nonoptimal termination reasons remain unknown. NOT_APPLICABLE baseline batches are not counted as routing solves; failures are not excluded from runtime distributions.



## Slack usage



| alert_rate | lambda | method | constraint_type | enabled | nominal_tolerance | batches | feasible_batches | failed_batches | applicable_batches | batches_using_slack | percent_feasible_using_slack | mean_slack | median_slack | max_slack |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | FairDefer-0.02 | eo | True | 0.02 | 109 | 109 | 0 | 104 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.0114 | FairDefer-0.02 | def | True | 0.02 | 109 | 109 | 0 | 109 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.0114 | FairDefer-0.02 | cost | False | NA | 109 | 109 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.05 | 0.0114 | FairDefer-0.05 | eo | True | 0.05 | 109 | 109 | 0 | 104 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.0114 | FairDefer-0.05 | def | True | 0.02 | 109 | 109 | 0 | 109 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.0114 | FairDefer-0.05 | cost | False | NA | 109 | 109 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.05 | 0.057 | FairDefer-0.02 | eo | True | 0.02 | 116 | 116 | 0 | 111 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.057 | FairDefer-0.02 | def | True | 0.02 | 116 | 116 | 0 | 116 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.057 | FairDefer-0.02 | cost | False | NA | 116 | 116 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.05 | 0.057 | FairDefer-0.05 | eo | True | 0.05 | 116 | 116 | 0 | 111 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.057 | FairDefer-0.05 | def | True | 0.02 | 116 | 116 | 0 | 116 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.057 | FairDefer-0.05 | cost | False | NA | 116 | 116 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.05 | 0.285 | FairDefer-0.02 | eo | True | 0.02 | 123 | 123 | 0 | 117 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.285 | FairDefer-0.02 | def | True | 0.02 | 123 | 123 | 0 | 123 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.285 | FairDefer-0.02 | cost | False | NA | 123 | 123 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.05 | 0.285 | FairDefer-0.05 | eo | True | 0.05 | 123 | 123 | 0 | 117 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.285 | FairDefer-0.05 | def | True | 0.02 | 123 | 123 | 0 | 123 | 0 | 0 | 0 | 0 | 0 |
| 0.05 | 0.285 | FairDefer-0.05 | cost | False | NA | 123 | 123 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.15 | 0.0114 | FairDefer-0.02 | eo | True | 0.02 | 315 | 315 | 0 | 307 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.0114 | FairDefer-0.02 | def | True | 0.02 | 315 | 315 | 0 | 315 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.0114 | FairDefer-0.02 | cost | False | NA | 315 | 315 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.15 | 0.0114 | FairDefer-0.05 | eo | True | 0.05 | 315 | 315 | 0 | 307 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.0114 | FairDefer-0.05 | def | True | 0.02 | 315 | 315 | 0 | 315 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.0114 | FairDefer-0.05 | cost | False | NA | 315 | 315 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.15 | 0.057 | FairDefer-0.02 | eo | True | 0.02 | 319 | 319 | 0 | 315 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.057 | FairDefer-0.02 | def | True | 0.02 | 319 | 319 | 0 | 319 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.057 | FairDefer-0.02 | cost | False | NA | 319 | 319 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.15 | 0.057 | FairDefer-0.05 | eo | True | 0.05 | 319 | 319 | 0 | 315 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.057 | FairDefer-0.05 | def | True | 0.02 | 319 | 319 | 0 | 319 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.057 | FairDefer-0.05 | cost | False | NA | 319 | 319 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.15 | 0.285 | FairDefer-0.02 | eo | True | 0.02 | 328 | 328 | 0 | 323 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.285 | FairDefer-0.02 | def | True | 0.02 | 328 | 328 | 0 | 328 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.285 | FairDefer-0.02 | cost | False | NA | 328 | 328 | 0 | 0 | 0 | NA | NA | NA | NA |
| 0.15 | 0.285 | FairDefer-0.05 | eo | True | 0.05 | 328 | 328 | 0 | 323 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.285 | FairDefer-0.05 | def | True | 0.02 | 328 | 328 | 0 | 328 | 0 | 0 | 0 | 0 | 0 |
| 0.15 | 0.285 | FairDefer-0.05 | cost | False | NA | 328 | 328 | 0 | 0 | 0 | NA | NA | NA | NA |

Slack statistics sum the variables of each constraint type within a batch. Feasible zero-slack batches remain in the denominator; failed and inapplicable batches are separately counted. Disabled cost parity is NA, not evidence of strict satisfaction. Realised disparities below are separate from nominal tolerances and optimisation slack.



## Main utility and fairness results



| alert_rate | lambda | method | trials_complete | cost_per100_mean | cost_per100_ci95_half | cost_per100_n | delta_eo_mean | delta_eo_ci95_half | delta_eo_n | delta_def_mean | delta_def_ci95_half | delta_def_n | delta_cost_mean | delta_cost_ci95_half | delta_cost_n | delta_conc_mean | delta_conc_ci95_half | delta_conc_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | DeCCaF | 25 | 0.949744 | 0.038151 | 25 | 0.00782604 | 0.00319042 | 25 | 0.0688772 | 0.0250315 | 25 | 0.00126172 | 0.000457582 | 25 | 0.384274 | 0.0862094 | 25 |
| 0.05 | 0.0114 | FR | 25 | 0.934882 | 0.00180161 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.000443502 | 1.8515e-05 | 25 | NA | NA | 0 |
| 0.05 | 0.0114 | FairDefer-0.02 | 25 | 0.941311 | 0.0348202 | 25 | 0.00779411 | 0.00285549 | 25 | 0.0230474 | 0.00309365 | 25 | 0.00139753 | 0.000480825 | 25 | 0.37381 | 0.0822051 | 25 |
| 0.05 | 0.0114 | FairDefer-0.05 | 25 | 0.941224 | 0.0358399 | 25 | 0.00802606 | 0.00294174 | 25 | 0.023041 | 0.0030992 | 25 | 0.00146998 | 0.000480226 | 25 | 0.372164 | 0.0823168 | 25 |
| 0.05 | 0.0114 | OC | 25 | 0.934744 | 0.00180212 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.000446017 | 1.8911e-05 | 25 | NA | NA | 0 |
| 0.05 | 0.0114 | OvA | 25 | 0.953825 | 0.0330018 | 25 | 0.00995502 | 0.00261929 | 25 | 0.0675643 | 0.022205 | 25 | 0.00144899 | 0.000412181 | 25 | 0.336401 | 0.077957 | 25 |
| 0.05 | 0.0114 | Random | 25 | 5.7982 | 0.27402 | 25 | 0.0443317 | 0.0134281 | 25 | 0.00577897 | 0.00211667 | 25 | 0.0161644 | 0.00330598 | 25 | 0.0507868 | 0.00107718 | 25 |
| 0.05 | 0.0114 | WorkerRates | 25 | 0.959781 | 0.027401 | 25 | 0.00778691 | 0.00263959 | 25 | 0.0264552 | 0.00550937 | 25 | 0.00152699 | 0.00044552 | 25 | 0.400405 | 0.0842539 | 24 |
| 0.05 | 0.057 | DeCCaF | 25 | 2.94145 | 0.123447 | 25 | 0.0379936 | 0.00953382 | 25 | 0.057675 | 0.0145605 | 25 | 0.00439574 | 0.00153286 | 25 | 0.115546 | 0.00957126 | 25 |
| 0.05 | 0.057 | FR | 25 | 4.68882 | 0.00833873 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.00218974 | 9.17234e-05 | 25 | NA | NA | 0 |
| 0.05 | 0.057 | FairDefer-0.02 | 25 | 2.96257 | 0.12296 | 25 | 0.0310008 | 0.00899269 | 25 | 0.0240306 | 0.00356618 | 25 | 0.00405889 | 0.0013356 | 25 | 0.11508 | 0.00912633 | 25 |
| 0.05 | 0.057 | FairDefer-0.05 | 25 | 2.94388 | 0.12061 | 25 | 0.0345595 | 0.00958893 | 25 | 0.0248393 | 0.00295989 | 25 | 0.00447012 | 0.00149257 | 25 | 0.114799 | 0.00943407 | 25 |
| 0.05 | 0.057 | OC | 25 | 4.85589 | 0.0431211 | 25 | 0.00982562 | 0.00334161 | 25 | 0 | 0 | 25 | 0.00277325 | 0.000616817 | 25 | NA | NA | 0 |
| 0.05 | 0.057 | OvA | 25 | 3.38272 | 0.176512 | 25 | 0.0337783 | 0.00779066 | 25 | 0.0626651 | 0.0146899 | 25 | 0.00328234 | 0.00155422 | 25 | 0.0957224 | 0.00821494 | 25 |
| 0.05 | 0.057 | Random | 25 | 6.5968 | 0.31991 | 25 | 0.0404537 | 0.0149618 | 25 | 0.00623516 | 0.0016871 | 25 | 0.0178143 | 0.00356304 | 25 | 0.0515794 | 0.00134296 | 25 |
| 0.05 | 0.057 | WorkerRates | 25 | 3.77091 | 0.119466 | 25 | 0.0396553 | 0.0106477 | 25 | 0.064208 | 0.00262376 | 25 | 0.00470085 | 0.00136703 | 25 | 0.069489 | 0.00192856 | 25 |
| 0.05 | 0.285 | DeCCaF | 25 | 5.46887 | 0.229191 | 25 | 0.061398 | 0.0144974 | 25 | 0.0401334 | 0.0142826 | 25 | 0.00829257 | 0.00264426 | 25 | 0.100585 | 0.00624233 | 25 |
| 0.05 | 0.285 | FR | 25 | 23.5215 | 0.038215 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.0120273 | 0.000450637 | 25 | NA | NA | 0 |
| 0.05 | 0.285 | FairDefer-0.02 | 25 | 5.49894 | 0.229545 | 25 | 0.0396866 | 0.0124433 | 25 | 0.0184098 | 0.00375642 | 25 | 0.0070047 | 0.00196188 | 25 | 0.0993351 | 0.00652566 | 25 |
| 0.05 | 0.285 | FairDefer-0.05 | 25 | 5.4793 | 0.231744 | 25 | 0.0516894 | 0.0130748 | 25 | 0.0188347 | 0.00356504 | 25 | 0.00735525 | 0.00244516 | 25 | 0.100107 | 0.00611065 | 25 |
| 0.05 | 0.285 | OC | 25 | 14.7081 | 0.137719 | 25 | 0.118242 | 0.0068912 | 25 | 0 | 0 | 25 | 0.00915898 | 0.00172732 | 25 | NA | NA | 0 |
| 0.05 | 0.285 | OvA | 25 | 6.64293 | 0.273382 | 25 | 0.0480545 | 0.0134048 | 25 | 0.0235475 | 0.00911191 | 25 | 0.0105199 | 0.00315162 | 25 | 0.0831562 | 0.00600074 | 25 |
| 0.05 | 0.285 | Random | 25 | 9.95447 | 0.379225 | 25 | 0.0400495 | 0.0136768 | 25 | 0.00519586 | 0.00167662 | 25 | 0.0183325 | 0.0045473 | 25 | 0.0511977 | 0.00156496 | 25 |
| 0.05 | 0.285 | WorkerRates | 25 | 8.13474 | 0.26416 | 25 | 0.0837223 | 0.0190253 | 25 | 0.0367071 | 0.00652125 | 25 | 0.00917324 | 0.00265491 | 25 | 0.0761725 | 0.00337209 | 25 |
| 0.15 | 0.0114 | DeCCaF | 25 | 0.751059 | 0.0328309 | 25 | 0.0232876 | 0.00603244 | 25 | 0.0928029 | 0.0205486 | 25 | 0.00129945 | 0.000335392 | 25 | 0.165772 | 0.015382 | 25 |
| 0.15 | 0.0114 | FR | 25 | 1.0409 | 0.000815221 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.00033823 | 6.95566e-06 | 25 | NA | NA | 0 |
| 0.15 | 0.0114 | FairDefer-0.02 | 25 | 0.745104 | 0.0353063 | 25 | 0.0178249 | 0.00616664 | 25 | 0.0238351 | 0.00288593 | 25 | 0.00129361 | 0.00038211 | 25 | 0.161233 | 0.0144576 | 25 |
| 0.15 | 0.0114 | FairDefer-0.05 | 25 | 0.744764 | 0.0358193 | 25 | 0.0187836 | 0.00618856 | 25 | 0.0233087 | 0.00319202 | 25 | 0.00134234 | 0.000399759 | 25 | 0.161527 | 0.0143271 | 25 |
| 0.15 | 0.0114 | OC | 25 | 1.0664 | 0.00635153 | 25 | 0.00498137 | 0.00134386 | 25 | 0 | 0 | 25 | 0.0003545 | 0.000120664 | 25 | NA | NA | 0 |
| 0.15 | 0.0114 | OvA | 25 | 0.822507 | 0.0336352 | 25 | 0.0202013 | 0.00457848 | 25 | 0.0940429 | 0.0210028 | 25 | 0.00102614 | 0.00039495 | 25 | 0.139084 | 0.0145444 | 25 |
| 0.15 | 0.0114 | Random | 25 | 2.9019 | 0.141769 | 25 | 0.0421093 | 0.0109622 | 25 | 0.00368962 | 0.00105758 | 25 | 0.0109489 | 0.00200214 | 25 | 0.0467238 | 0.000579909 | 25 |
| 0.15 | 0.0114 | WorkerRates | 25 | 0.924598 | 0.028452 | 25 | 0.0168385 | 0.00440423 | 25 | 0.108591 | 0.00314882 | 25 | 0.000972265 | 0.000324826 | 25 | 0.0978011 | 0.00426406 | 25 |
| 0.15 | 0.057 | DeCCaF | 25 | 1.6008 | 0.0688794 | 25 | 0.0401801 | 0.00880539 | 25 | 0.0305841 | 0.00771163 | 25 | 0.00202268 | 0.000609102 | 25 | 0.11298 | 0.00820297 | 25 |
| 0.15 | 0.057 | FR | 25 | 5.2115 | 0.00394966 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.00169081 | 3.27222e-05 | 25 | NA | NA | 0 |
| 0.15 | 0.057 | FairDefer-0.02 | 25 | 1.62062 | 0.0679172 | 25 | 0.0269012 | 0.0082862 | 25 | 0.0185773 | 0.00300274 | 25 | 0.00241999 | 0.000738333 | 25 | 0.11082 | 0.00828118 | 25 |
| 0.15 | 0.057 | FairDefer-0.05 | 25 | 1.61187 | 0.0736805 | 25 | 0.0382843 | 0.00839296 | 25 | 0.0179816 | 0.00312243 | 25 | 0.00175332 | 0.000585021 | 25 | 0.112003 | 0.00806973 | 25 |
| 0.15 | 0.057 | OC | 25 | 4.17097 | 0.0328829 | 25 | 0.0811072 | 0.00603676 | 25 | 0 | 0 | 25 | 0.00128405 | 0.000489244 | 25 | NA | NA | 0 |
| 0.15 | 0.057 | OvA | 25 | 1.99866 | 0.0812881 | 25 | 0.04068 | 0.00987194 | 25 | 0.0416031 | 0.00816296 | 25 | 0.00259792 | 0.000946029 | 25 | 0.0956503 | 0.00588524 | 25 |
| 0.15 | 0.057 | Random | 25 | 3.64982 | 0.14235 | 25 | 0.0356697 | 0.012288 | 25 | 0.00365651 | 0.00132444 | 25 | 0.0106373 | 0.00209209 | 25 | 0.0463289 | 0.00051487 | 25 |
| 0.15 | 0.057 | WorkerRates | 25 | 2.48918 | 0.0876059 | 25 | 0.0525139 | 0.0111075 | 25 | 0.0185445 | 0.00515924 | 25 | 0.00282493 | 0.000864548 | 25 | 0.0627961 | 0.00168379 | 25 |
| 0.15 | 0.285 | DeCCaF | 25 | 2.61214 | 0.122972 | 25 | 0.0763012 | 0.0149372 | 25 | 0.0781241 | 0.0207014 | 25 | 0.00261794 | 0.000976391 | 25 | 0.122583 | 0.00628079 | 25 |
| 0.15 | 0.285 | FR | 25 | 26.118 | 0.0175114 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.00866697 | 0.000196052 | 25 | NA | NA | 0 |
| 0.15 | 0.285 | FairDefer-0.02 | 25 | 2.63198 | 0.126935 | 25 | 0.0346384 | 0.0112729 | 25 | 0.0165732 | 0.0034791 | 25 | 0.00343608 | 0.000811417 | 25 | 0.124113 | 0.0070836 | 25 |
| 0.15 | 0.285 | FairDefer-0.05 | 25 | 2.62732 | 0.124752 | 25 | 0.0528063 | 0.0118022 | 25 | 0.0149784 | 0.00359783 | 25 | 0.00260007 | 0.000839684 | 25 | 0.125127 | 0.00649424 | 25 |
| 0.15 | 0.285 | OC | 25 | 7.44493 | 0.0613039 | 25 | 0.134436 | 0.00601404 | 25 | 0 | 0 | 25 | 0.0152094 | 0.00089697 | 25 | NA | NA | 0 |
| 0.15 | 0.285 | OvA | 25 | 3.22921 | 0.142639 | 25 | 0.0640524 | 0.0142546 | 25 | 0.0502653 | 0.0158687 | 25 | 0.00440724 | 0.00148962 | 25 | 0.105867 | 0.00501591 | 25 |
| 0.15 | 0.285 | Random | 25 | 7.01992 | 0.302801 | 25 | 0.0339779 | 0.0105708 | 25 | 0.00297577 | 0.000765759 | 25 | 0.0133251 | 0.00337617 | 25 | 0.046533 | 0.000680097 | 25 |
| 0.15 | 0.285 | WorkerRates | 25 | 4.27208 | 0.143117 | 25 | 0.125618 | 0.0114182 | 25 | 0.105861 | 0.0021574 | 25 | 0.00307154 | 0.00112069 | 25 | 0.118655 | 0.00500431 | 25 |

Primary Cost/100 is realised cost per 100 alerts. Full-stream cost and expected_assignment_cost remain separately named in processed/trials.csv. Undefined metrics retain their finite-observation counts; failed comparisons do not receive complete-case confirmatory means.



## FairDefer vs OvA



| alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | baseline | paired_trials | trial_ids | win_rate | ties | cost_difference_mean | cost_difference_ci95_half | cost_difference_n | cost_difference_missing_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | -0.0125134 | 0.0316572 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | -0.0126009 | 0.0329236 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.96 | 0 | -0.420148 | 0.129035 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.438836 | 0.115236 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.14399 | 0.163435 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.16363 | 0.170951 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.92 | 0 | -0.0774032 | 0.0250415 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.92 | 0 | -0.0777435 | 0.0252465 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.378035 | 0.0598912 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.386792 | 0.0592022 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.597235 | 0.0998886 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.601893 | 0.0962826 | 25 | 0 |



## FairDefer vs DeCCaF



| alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | baseline | paired_trials | trial_ids | win_rate | ties | cost_difference_mean | cost_difference_ci95_half | cost_difference_n | cost_difference_missing_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.6 | 0 | -0.00843258 | 0.00907689 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.64 | 0 | -0.00852011 | 0.00869817 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.44 | 0 | 0.0211207 | 0.0368075 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.44 | 2 | 0.00243264 | 0.0163387 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | 0.03007 | 0.0433417 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | 0.010432 | 0.0395575 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.6 | 0 | -0.00595517 | 0.00870543 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | -0.00629541 | 0.00862711 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.24 | 0 | 0.0198249 | 0.0147332 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.32 | 0 | 0.0110679 | 0.00891705 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.36 | 0 | 0.0198355 | 0.0204751 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.32 | 0 | 0.0151776 | 0.0137229 | 25 | 0 |



## Paired fairness–utility differences



| alert_rate | lambda | method | baseline | complete_pairs | comparison_valid | cost_per100_difference_mean | cost_per100_difference_ci95_half | delta_eo_difference_mean | delta_eo_difference_ci95_half | delta_def_difference_mean | delta_def_difference_ci95_half | delta_cost_difference_mean | delta_cost_difference_ci95_half | delta_conc_difference_mean | delta_conc_difference_ci95_half | relative_cost_difference_mean | relative_cost_difference_ci95_half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | FairDefer-0.02 | DeCCaF | 25 | True | -0.00843258 | 0.00907689 | -3.19298e-05 | 0.00151201 | -0.0458298 | 0.0227665 | 0.000135817 | 0.000304282 | -0.0104637 | 0.0315075 | -0.00802379 | 0.00916703 |
| 0.05 | 0.0114 | FairDefer-0.02 | OvA | 25 | True | -0.0125134 | 0.0316572 | -0.00216091 | 0.00256308 | -0.044517 | 0.0203053 | -5.14509e-05 | 0.000488513 | 0.0374092 | 0.0361351 | -0.0105207 | 0.032732 |
| 0.05 | 0.0114 | FairDefer-0.05 | DeCCaF | 25 | True | -0.00852011 | 0.00869817 | 0.000200012 | 0.001467 | -0.0458361 | 0.0227591 | 0.000208264 | 0.000296929 | -0.0121099 | 0.0315002 | -0.00833447 | 0.00905992 |
| 0.05 | 0.0114 | FairDefer-0.05 | OvA | 25 | True | -0.0126009 | 0.0329236 | -0.00192897 | 0.00247694 | -0.0445233 | 0.0202752 | 2.09966e-05 | 0.000462735 | 0.035763 | 0.0361165 | -0.0105593 | 0.0340311 |
| 0.05 | 0.057 | FairDefer-0.02 | DeCCaF | 25 | True | 0.0211207 | 0.0368075 | -0.00699281 | 0.00420925 | -0.0336444 | 0.0126489 | -0.000336849 | 0.000887161 | -0.000465377 | 0.00228803 | 0.00771713 | 0.0123745 |
| 0.05 | 0.057 | FairDefer-0.02 | OvA | 25 | True | -0.420148 | 0.129035 | -0.00277752 | 0.0113722 | -0.0386345 | 0.013607 | 0.000776547 | 0.00216846 | 0.0193581 | 0.0071996 | -0.118432 | 0.0336312 |
| 0.05 | 0.057 | FairDefer-0.05 | DeCCaF | 25 | True | 0.00243264 | 0.0163387 | -0.00343413 | 0.00333538 | -0.0328357 | 0.0127612 | 7.43773e-05 | 0.000562871 | -0.000747296 | 0.00164055 | 0.00117713 | 0.00583698 |
| 0.05 | 0.057 | FairDefer-0.05 | OvA | 25 | True | -0.438836 | 0.115236 | 0.000781155 | 0.0121892 | -0.0378258 | 0.013387 | 0.00118777 | 0.00230402 | 0.0190762 | 0.00741151 | -0.124725 | 0.0288003 |
| 0.05 | 0.285 | FairDefer-0.02 | DeCCaF | 25 | True | 0.03007 | 0.0433417 | -0.0217114 | 0.0115046 | -0.0217236 | 0.0133237 | -0.00128787 | 0.00170278 | -0.00125007 | 0.00152592 | 0.00569332 | 0.00842412 |
| 0.05 | 0.285 | FairDefer-0.02 | OvA | 25 | True | -1.14399 | 0.163435 | -0.00836793 | 0.0151094 | -0.00513767 | 0.00883538 | -0.00351519 | 0.00293265 | 0.0161789 | 0.00421034 | -0.170713 | 0.0223571 |
| 0.05 | 0.285 | FairDefer-0.05 | DeCCaF | 25 | True | 0.010432 | 0.0395575 | -0.00970859 | 0.00762923 | -0.0212987 | 0.0119544 | -0.000937319 | 0.0010293 | -0.000477929 | 0.00107679 | 0.0019444 | 0.00772151 |
| 0.05 | 0.285 | FairDefer-0.05 | OvA | 25 | True | -1.16363 | 0.170951 | 0.00363489 | 0.0140899 | -0.00471278 | 0.00764758 | -0.00316464 | 0.00319797 | 0.0169511 | 0.0039965 | -0.173604 | 0.0233545 |
| 0.15 | 0.0114 | FairDefer-0.02 | DeCCaF | 25 | True | -0.00595517 | 0.00870543 | -0.00546274 | 0.00180231 | -0.0689678 | 0.0184917 | -5.83158e-06 | 0.000198099 | -0.00453931 | 0.00351732 | -0.00843025 | 0.0114473 |
| 0.15 | 0.0114 | FairDefer-0.02 | OvA | 25 | True | -0.0774032 | 0.0250415 | -0.00237637 | 0.00519825 | -0.0702078 | 0.0189656 | 0.000267476 | 0.000491879 | 0.0221488 | 0.00628486 | -0.0930994 | 0.0285384 |
| 0.15 | 0.0114 | FairDefer-0.05 | DeCCaF | 25 | True | -0.00629541 | 0.00862711 | -0.00450403 | 0.00204906 | -0.0694942 | 0.0181875 | 4.28972e-05 | 0.00019921 | -0.00424541 | 0.00349137 | -0.00911091 | 0.0117147 |
| 0.15 | 0.0114 | FairDefer-0.05 | OvA | 25 | True | -0.0777435 | 0.0252465 | -0.00141766 | 0.00521536 | -0.0707342 | 0.0186058 | 0.000316205 | 0.000497014 | 0.0224427 | 0.00631991 | -0.0936361 | 0.0291376 |
| 0.15 | 0.057 | FairDefer-0.02 | DeCCaF | 25 | True | 0.0198249 | 0.0147332 | -0.013279 | 0.00710173 | -0.0120069 | 0.00577209 | 0.000397311 | 0.000414537 | -0.00215979 | 0.0016406 | 0.0129708 | 0.00964758 |
| 0.15 | 0.057 | FairDefer-0.02 | OvA | 25 | True | -0.378035 | 0.0598912 | -0.0137789 | 0.0134413 | -0.0230258 | 0.00668015 | -0.000177938 | 0.00111871 | 0.01517 | 0.00478499 | -0.187179 | 0.0273555 |
| 0.15 | 0.057 | FairDefer-0.05 | DeCCaF | 25 | True | 0.0110679 | 0.00891705 | -0.00189581 | 0.00342109 | -0.0126025 | 0.00505667 | -0.000269352 | 0.000336451 | -0.000976773 | 0.000570646 | 0.00630522 | 0.00556635 |
| 0.15 | 0.057 | FairDefer-0.05 | OvA | 25 | True | -0.386792 | 0.0592022 | -0.0023957 | 0.011898 | -0.0236215 | 0.00615993 | -0.000844601 | 0.000916333 | 0.016353 | 0.00468822 | -0.192182 | 0.0280406 |
| 0.15 | 0.285 | FairDefer-0.02 | DeCCaF | 25 | True | 0.0198355 | 0.0204751 | -0.0416628 | 0.0121081 | -0.0615509 | 0.0208697 | 0.000818142 | 0.00107853 | 0.00152956 | 0.00267123 | 0.00745231 | 0.00783587 |
| 0.15 | 0.285 | FairDefer-0.02 | OvA | 25 | True | -0.597235 | 0.0998886 | -0.029414 | 0.0141702 | -0.0336922 | 0.0157507 | -0.000971159 | 0.0014999 | 0.018246 | 0.00569668 | -0.183188 | 0.0280334 |
| 0.15 | 0.285 | FairDefer-0.05 | DeCCaF | 25 | True | 0.0151776 | 0.0137229 | -0.023495 | 0.0081662 | -0.0631457 | 0.0190459 | -1.78695e-05 | 0.000841842 | 0.00254356 | 0.00155455 | 0.00586041 | 0.0052745 |
| 0.15 | 0.285 | FairDefer-0.05 | OvA | 25 | True | -0.601893 | 0.0962826 | -0.0112462 | 0.0130207 | -0.035287 | 0.0148517 | -0.00180717 | 0.00146189 | 0.01926 | 0.00528114 | -0.184677 | 0.0261905 |

Differences are FairDefer minus baseline; positive cost/disparity differences are increases. Raw paired differences, including failed/missing pairs, are retained. No global superiority interpretation is implied.



## Observed anomalies and limitations



All failures, nonoptimal solves, slack and undefined metrics remain in the linked inventories. Negative comparisons are retained. Unqualified claims of modest/substantial/close have no predefined numerical threshold and are not certified.

Month-7 labels were excluded from audited model fitting, calibration, tuning, threshold selection, fairness-parameter selection and configuration-selection procedures. Labels were parsed for validity checks; this is not a claim of literal inaccessibility. The detailed leakage audit is retrospective, not an OS-level access attestation.

Two-sided Student-t: mean +/- t(0.975,n-1) * sample_sd(ddof=1)/sqrt(n). n=25 and df=24 for a complete finite metric. Undefined metrics retain missing counts; n<25 is not labelled a complete 25-observation CI. Trials vary simulation, model fitting, validation partition, capacities and batching on the same BAF dataset. These intervals are conditional simulation/training uncertainty, not independently sampled datasets or population-level uncertainty about real human reviewers.

Simulated experts, one temporal test period and fixed-dataset trial variation limit generalisation. No new significance test or post-hoc tuning was introduced.



## Manuscript reconciliation and remaining gates



See main_manuscript_claim_audit.md. Empirical manuscript contents remain unchanged. Full-study EO reliability/calibration, ablations, group and capacity sensitivity, Pareto, scalability, full audit and final tests remain required.
