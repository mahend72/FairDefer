# Submission verification report



Deadline-amended submission only. The originally planned full study is NOT complete. Pareto (9,750 planned evaluations) was excluded before results existed for deadline/compute reasons. No reduced grid or outcome-selected subset is substituted.



## Completeness

| phase | planned_scenarios | accounted_scenarios | complete_scenarios | failed_scenarios |
|---|---|---|---|---|
| main | 1200 | 1200 | 1200 | 0 |
| ablation | 750 | 750 | 745 | 5 |
| groups | 600 | 600 | 600 | 0 |
| capacities | 600 | 600 | 600 | 0 |
| scalability | 500 | 500 | 500 | 0 |

Failed full-trial metrics are unavailable, not zero. All five failed ablation records and every partial batch remain sealed. UNKNOWN without an incumbent is not proven infeasibility. No experimental retry was performed by the submission workflow.



## Temporal integrity and dataset

| month | n | fraud_n | prevalence |
|---|---|---|---|
| 0 | 132440 | 1500 | 0.0113259 |
| 1 | 127620 | 1198 | 0.00938724 |
| 2 | 136979 | 1198 | 0.00874587 |
| 3 | 150936 | 1392 | 0.00922245 |
| 4 | 127691 | 1452 | 0.0113712 |
| 5 | 119323 | 1411 | 0.011825 |
| 6 | 108168 | 1450 | 0.0134051 |
| 7 | 96843 | 1428 | 0.0147455 |

Months 0–3 upstream training; 4–5 downstream/HEM training; 6 tuning/calibration/threshold selection; 7 held-out evaluation. Month-7 labels were parsed for validity checks but excluded from all audited fitting, calibration, tuning, threshold, fairness-parameter and configuration-selection paths. The audit is retrospective, not proof of literal inaccessibility. See audit/leakage_audit.json and certified phase input audits.



## Alerting

| alert_rate | lambda | trials | realised_rate_min | realised_rate_max | alerts_min | alerts_max | fraud_min | fraud_max | prevalence_min | prevalence_max |
|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | 25 | 0.037566 | 0.0436583 | 3638 | 4228 | 678 | 732 | 0.173132 | 0.187466 |
| 0.05 | 0.057 | 25 | 0.0386605 | 0.0441952 | 3744 | 4280 | 684 | 744 | 0.171381 | 0.184375 |
| 0.05 | 0.285 | 25 | 0.0395589 | 0.0453931 | 3831 | 4396 | 687 | 752 | 0.16879 | 0.182198 |
| 0.15 | 0.0114 | 25 | 0.11625 | 0.129364 | 11258 | 12528 | 1014 | 1060 | 0.0839194 | 0.0907799 |
| 0.15 | 0.057 | 25 | 0.11879 | 0.132926 | 11504 | 12873 | 1026 | 1063 | 0.0821875 | 0.0891864 |
| 0.15 | 0.285 | 25 | 0.122766 | 0.137439 | 11889 | 13310 | 1029 | 1074 | 0.0806912 | 0.0873076 |

Month-6 selection-score quantile(1-ar, method=higher), then score>=threshold including ties. Thresholds frozen for month 7; nominal rates are not held-out quotas. All 150 trial/regime thresholds/counts/fraud counts/prevalences are in submission/processed/test_alerts.csv.



## Statistical interpretation

Two-sided Student-t: mean +/- t(0.975,n-1) * sample_sd(ddof=1)/sqrt(n). n=25 and df=24 for a complete finite metric. Undefined metrics retain missing counts; n<25 is not labelled a complete 25-observation CI. Trials vary simulation, model fitting, validation partition, capacities and batching on the same BAF dataset. These intervals are conditional simulation/training uncertainty, not independently sampled datasets or population-level uncertainty about real human reviewers.

All included original trials retained. Descriptive n<25 summaries explicitly identify available n and cannot support a complete 25-pair comparison. The primary Cost/100 denominator is alerted cases. Expected assignment cost and CP-SAT penalized objective are separate from realised test cost. EO trial gaps and eligible-batch proxy reliability also have distinct populations.



## Main utility and routing fairness

| alert_rate | lambda | method | cost_per100_mean | cost_per100_ci95_half | cost_per100_n | delta_eo_mean | delta_eo_ci95_half | delta_eo_n | delta_def_mean | delta_def_ci95_half | delta_def_n | delta_cost_mean | delta_cost_ci95_half | delta_cost_n | delta_conc_mean | delta_conc_ci95_half | delta_conc_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | DeCCaF | 0.949744 | 0.038151 | 25 | 0.00782604 | 0.00319042 | 25 | 0.0688772 | 0.0250315 | 25 | 0.00126172 | 0.000457582 | 25 | 0.384274 | 0.0862094 | 25 |
| 0.05 | 0.0114 | FR | 0.934882 | 0.00180161 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.000443502 | 1.8515e-05 | 25 | NA | NA | 0 |
| 0.05 | 0.0114 | FairDefer-0.02 | 0.941311 | 0.0348202 | 25 | 0.00779411 | 0.00285549 | 25 | 0.0230474 | 0.00309365 | 25 | 0.00139753 | 0.000480825 | 25 | 0.37381 | 0.0822051 | 25 |
| 0.05 | 0.0114 | FairDefer-0.05 | 0.941224 | 0.0358399 | 25 | 0.00802606 | 0.00294174 | 25 | 0.023041 | 0.0030992 | 25 | 0.00146998 | 0.000480226 | 25 | 0.372164 | 0.0823168 | 25 |
| 0.05 | 0.0114 | OC | 0.934744 | 0.00180212 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.000446017 | 1.8911e-05 | 25 | NA | NA | 0 |
| 0.05 | 0.0114 | OvA | 0.953825 | 0.0330018 | 25 | 0.00995502 | 0.00261929 | 25 | 0.0675643 | 0.022205 | 25 | 0.00144899 | 0.000412181 | 25 | 0.336401 | 0.077957 | 25 |
| 0.05 | 0.0114 | Random | 5.7982 | 0.27402 | 25 | 0.0443317 | 0.0134281 | 25 | 0.00577897 | 0.00211667 | 25 | 0.0161644 | 0.00330598 | 25 | 0.0507868 | 0.00107718 | 25 |
| 0.05 | 0.0114 | WorkerRates | 0.959781 | 0.027401 | 25 | 0.00778691 | 0.00263959 | 25 | 0.0264552 | 0.00550937 | 25 | 0.00152699 | 0.00044552 | 25 | 0.400405 | 0.0842539 | 24 |
| 0.05 | 0.057 | DeCCaF | 2.94145 | 0.123447 | 25 | 0.0379936 | 0.00953382 | 25 | 0.057675 | 0.0145605 | 25 | 0.00439574 | 0.00153286 | 25 | 0.115546 | 0.00957126 | 25 |
| 0.05 | 0.057 | FR | 4.68882 | 0.00833873 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.00218974 | 9.17234e-05 | 25 | NA | NA | 0 |
| 0.05 | 0.057 | FairDefer-0.02 | 2.96257 | 0.12296 | 25 | 0.0310008 | 0.00899269 | 25 | 0.0240306 | 0.00356618 | 25 | 0.00405889 | 0.0013356 | 25 | 0.11508 | 0.00912633 | 25 |
| 0.05 | 0.057 | FairDefer-0.05 | 2.94388 | 0.12061 | 25 | 0.0345595 | 0.00958893 | 25 | 0.0248393 | 0.00295989 | 25 | 0.00447012 | 0.00149257 | 25 | 0.114799 | 0.00943407 | 25 |
| 0.05 | 0.057 | OC | 4.85589 | 0.0431211 | 25 | 0.00982562 | 0.00334161 | 25 | 0 | 0 | 25 | 0.00277325 | 0.000616817 | 25 | NA | NA | 0 |
| 0.05 | 0.057 | OvA | 3.38272 | 0.176512 | 25 | 0.0337783 | 0.00779066 | 25 | 0.0626651 | 0.0146899 | 25 | 0.00328234 | 0.00155422 | 25 | 0.0957224 | 0.00821494 | 25 |
| 0.05 | 0.057 | Random | 6.5968 | 0.31991 | 25 | 0.0404537 | 0.0149618 | 25 | 0.00623516 | 0.0016871 | 25 | 0.0178143 | 0.00356304 | 25 | 0.0515794 | 0.00134296 | 25 |
| 0.05 | 0.057 | WorkerRates | 3.77091 | 0.119466 | 25 | 0.0396553 | 0.0106477 | 25 | 0.064208 | 0.00262376 | 25 | 0.00470085 | 0.00136703 | 25 | 0.069489 | 0.00192856 | 25 |
| 0.05 | 0.285 | DeCCaF | 5.46887 | 0.229191 | 25 | 0.061398 | 0.0144974 | 25 | 0.0401334 | 0.0142826 | 25 | 0.00829257 | 0.00264426 | 25 | 0.100585 | 0.00624233 | 25 |
| 0.05 | 0.285 | FR | 23.5215 | 0.038215 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.0120273 | 0.000450637 | 25 | NA | NA | 0 |
| 0.05 | 0.285 | FairDefer-0.02 | 5.49894 | 0.229545 | 25 | 0.0396866 | 0.0124433 | 25 | 0.0184098 | 0.00375642 | 25 | 0.0070047 | 0.00196188 | 25 | 0.0993351 | 0.00652566 | 25 |
| 0.05 | 0.285 | FairDefer-0.05 | 5.4793 | 0.231744 | 25 | 0.0516894 | 0.0130748 | 25 | 0.0188347 | 0.00356504 | 25 | 0.00735525 | 0.00244516 | 25 | 0.100107 | 0.00611065 | 25 |
| 0.05 | 0.285 | OC | 14.7081 | 0.137719 | 25 | 0.118242 | 0.0068912 | 25 | 0 | 0 | 25 | 0.00915898 | 0.00172732 | 25 | NA | NA | 0 |
| 0.05 | 0.285 | OvA | 6.64293 | 0.273382 | 25 | 0.0480545 | 0.0134048 | 25 | 0.0235475 | 0.00911191 | 25 | 0.0105199 | 0.00315162 | 25 | 0.0831562 | 0.00600074 | 25 |
| 0.05 | 0.285 | Random | 9.95447 | 0.379225 | 25 | 0.0400495 | 0.0136768 | 25 | 0.00519586 | 0.00167662 | 25 | 0.0183325 | 0.0045473 | 25 | 0.0511977 | 0.00156496 | 25 |
| 0.05 | 0.285 | WorkerRates | 8.13474 | 0.26416 | 25 | 0.0837223 | 0.0190253 | 25 | 0.0367071 | 0.00652125 | 25 | 0.00917324 | 0.00265491 | 25 | 0.0761725 | 0.00337209 | 25 |
| 0.15 | 0.0114 | DeCCaF | 0.751059 | 0.0328309 | 25 | 0.0232876 | 0.00603244 | 25 | 0.0928029 | 0.0205486 | 25 | 0.00129945 | 0.000335392 | 25 | 0.165772 | 0.015382 | 25 |
| 0.15 | 0.0114 | FR | 1.0409 | 0.000815221 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.00033823 | 6.95566e-06 | 25 | NA | NA | 0 |
| 0.15 | 0.0114 | FairDefer-0.02 | 0.745104 | 0.0353063 | 25 | 0.0178249 | 0.00616664 | 25 | 0.0238351 | 0.00288593 | 25 | 0.00129361 | 0.00038211 | 25 | 0.161233 | 0.0144576 | 25 |
| 0.15 | 0.0114 | FairDefer-0.05 | 0.744764 | 0.0358193 | 25 | 0.0187836 | 0.00618856 | 25 | 0.0233087 | 0.00319202 | 25 | 0.00134234 | 0.000399759 | 25 | 0.161527 | 0.0143271 | 25 |
| 0.15 | 0.0114 | OC | 1.0664 | 0.00635153 | 25 | 0.00498137 | 0.00134386 | 25 | 0 | 0 | 25 | 0.0003545 | 0.000120664 | 25 | NA | NA | 0 |
| 0.15 | 0.0114 | OvA | 0.822507 | 0.0336352 | 25 | 0.0202013 | 0.00457848 | 25 | 0.0940429 | 0.0210028 | 25 | 0.00102614 | 0.00039495 | 25 | 0.139084 | 0.0145444 | 25 |
| 0.15 | 0.0114 | Random | 2.9019 | 0.141769 | 25 | 0.0421093 | 0.0109622 | 25 | 0.00368962 | 0.00105758 | 25 | 0.0109489 | 0.00200214 | 25 | 0.0467238 | 0.000579909 | 25 |
| 0.15 | 0.0114 | WorkerRates | 0.924598 | 0.028452 | 25 | 0.0168385 | 0.00440423 | 25 | 0.108591 | 0.00314882 | 25 | 0.000972265 | 0.000324826 | 25 | 0.0978011 | 0.00426406 | 25 |
| 0.15 | 0.057 | DeCCaF | 1.6008 | 0.0688794 | 25 | 0.0401801 | 0.00880539 | 25 | 0.0305841 | 0.00771163 | 25 | 0.00202268 | 0.000609102 | 25 | 0.11298 | 0.00820297 | 25 |
| 0.15 | 0.057 | FR | 5.2115 | 0.00394966 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.00169081 | 3.27222e-05 | 25 | NA | NA | 0 |
| 0.15 | 0.057 | FairDefer-0.02 | 1.62062 | 0.0679172 | 25 | 0.0269012 | 0.0082862 | 25 | 0.0185773 | 0.00300274 | 25 | 0.00241999 | 0.000738333 | 25 | 0.11082 | 0.00828118 | 25 |
| 0.15 | 0.057 | FairDefer-0.05 | 1.61187 | 0.0736805 | 25 | 0.0382843 | 0.00839296 | 25 | 0.0179816 | 0.00312243 | 25 | 0.00175332 | 0.000585021 | 25 | 0.112003 | 0.00806973 | 25 |
| 0.15 | 0.057 | OC | 4.17097 | 0.0328829 | 25 | 0.0811072 | 0.00603676 | 25 | 0 | 0 | 25 | 0.00128405 | 0.000489244 | 25 | NA | NA | 0 |
| 0.15 | 0.057 | OvA | 1.99866 | 0.0812881 | 25 | 0.04068 | 0.00987194 | 25 | 0.0416031 | 0.00816296 | 25 | 0.00259792 | 0.000946029 | 25 | 0.0956503 | 0.00588524 | 25 |
| 0.15 | 0.057 | Random | 3.64982 | 0.14235 | 25 | 0.0356697 | 0.012288 | 25 | 0.00365651 | 0.00132444 | 25 | 0.0106373 | 0.00209209 | 25 | 0.0463289 | 0.00051487 | 25 |
| 0.15 | 0.057 | WorkerRates | 2.48918 | 0.0876059 | 25 | 0.0525139 | 0.0111075 | 25 | 0.0185445 | 0.00515924 | 25 | 0.00282493 | 0.000864548 | 25 | 0.0627961 | 0.00168379 | 25 |
| 0.15 | 0.285 | DeCCaF | 2.61214 | 0.122972 | 25 | 0.0763012 | 0.0149372 | 25 | 0.0781241 | 0.0207014 | 25 | 0.00261794 | 0.000976391 | 25 | 0.122583 | 0.00628079 | 25 |
| 0.15 | 0.285 | FR | 26.118 | 0.0175114 | 25 | 0 | 0 | 25 | 0 | 0 | 25 | 0.00866697 | 0.000196052 | 25 | NA | NA | 0 |
| 0.15 | 0.285 | FairDefer-0.02 | 2.63198 | 0.126935 | 25 | 0.0346384 | 0.0112729 | 25 | 0.0165732 | 0.0034791 | 25 | 0.00343608 | 0.000811417 | 25 | 0.124113 | 0.0070836 | 25 |
| 0.15 | 0.285 | FairDefer-0.05 | 2.62732 | 0.124752 | 25 | 0.0528063 | 0.0118022 | 25 | 0.0149784 | 0.00359783 | 25 | 0.00260007 | 0.000839684 | 25 | 0.125127 | 0.00649424 | 25 |
| 0.15 | 0.285 | OC | 7.44493 | 0.0613039 | 25 | 0.134436 | 0.00601404 | 25 | 0 | 0 | 25 | 0.0152094 | 0.00089697 | 25 | NA | NA | 0 |
| 0.15 | 0.285 | OvA | 3.22921 | 0.142639 | 25 | 0.0640524 | 0.0142546 | 25 | 0.0502653 | 0.0158687 | 25 | 0.00440724 | 0.00148962 | 25 | 0.105867 | 0.00501591 | 25 |
| 0.15 | 0.285 | Random | 7.01992 | 0.302801 | 25 | 0.0339779 | 0.0105708 | 25 | 0.00297577 | 0.000765759 | 25 | 0.0133251 | 0.00337617 | 25 | 0.046533 | 0.000680097 | 25 |
| 0.15 | 0.285 | WorkerRates | 4.27208 | 0.143117 | 25 | 0.125618 | 0.0114182 | 25 | 0.105861 | 0.0021574 | 25 | 0.00307154 | 0.00112069 | 25 | 0.118655 | 0.00500431 | 25 |



## Pairing

The sealed main audit verified 150 trial-regime groups, including alerts, experts/observations, capacities, batch order, groups, risks and seeds. All paired comparisons below have 25 valid pairs. Later-phase pairing evidence remains in audit/submission/PHASE/audit/; no incomplete ablation pairs are promoted to complete comparisons.

| alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | baseline | paired_trials | trial_ids | win_rate | ties | cost_difference_mean | cost_difference_ci95_half | cost_difference_n | cost_difference_missing_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.48 | 0 | 0.00642963 | 0.0350522 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.48 | 0 | 0.0065675 | 0.0350505 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -4.85689 | 0.276971 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | -0.0125134 | 0.0316572 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.6 | 0 | -0.00843258 | 0.00907689 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.6 | 0 | -0.0184692 | 0.0416677 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.56 | 0 | 0.00634211 | 0.0360585 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.56 | 0 | 0.00647998 | 0.0360597 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -4.85697 | 0.27803 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | -0.0126009 | 0.0329236 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.64 | 0 | -0.00852011 | 0.00869817 | 25 | 0 |
| 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.64 | 0 | -0.0185568 | 0.0425526 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.72625 | 0.126734 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.89332 | 0.129567 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -3.63423 | 0.321869 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.96 | 0 | -0.420148 | 0.129035 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.44 | 0 | 0.0211207 | 0.0368075 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.808337 | 0.129363 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.74494 | 0.124404 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.912 | 0.132828 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -3.65291 | 0.307988 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.438836 | 0.115236 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.44 | 2 | 0.00243264 | 0.0163387 | 25 | 0 |
| 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.827025 | 0.12156 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -18.0226 | 0.236754 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -9.20915 | 0.233799 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -4.45554 | 0.349187 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.14399 | 0.163435 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | 0.03007 | 0.0433417 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -2.63581 | 0.300841 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -18.0422 | 0.237361 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -9.22879 | 0.239743 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -4.47518 | 0.352792 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.16363 | 0.170951 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | 0.010432 | 0.0395575 | 25 | 0 |
| 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -2.65545 | 0.302861 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.295799 | 0.0356155 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.321298 | 0.0356962 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -2.15679 | 0.139155 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.92 | 0 | -0.0774032 | 0.0250415 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.6 | 0 | -0.00595517 | 0.00870543 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.179494 | 0.0383549 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.296139 | 0.0361258 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.321638 | 0.0363497 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -2.15713 | 0.139713 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.92 | 0 | -0.0777435 | 0.0252465 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.52 | 0 | -0.00629541 | 0.00862711 | 25 | 0 |
| 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.179834 | 0.0387358 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -3.59087 | 0.0689491 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -2.55035 | 0.0645274 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -2.0292 | 0.137147 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.378035 | 0.0598912 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.24 | 0 | 0.0198249 | 0.0147332 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.868551 | 0.0887738 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -3.59963 | 0.0747286 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -2.55911 | 0.0698941 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -2.03795 | 0.138253 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.386792 | 0.0592022 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.32 | 0 | 0.0110679 | 0.00891705 | 25 | 0 |
| 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.877308 | 0.0910793 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -23.486 | 0.130139 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -4.81295 | 0.127748 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -4.38794 | 0.298157 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.597235 | 0.0998886 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.36 | 0 | 0.0198355 | 0.0204751 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.6401 | 0.157268 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | FR | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -23.4907 | 0.128327 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | OC | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -4.81761 | 0.125229 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | Random | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -4.3926 | 0.300731 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | OvA | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -0.601893 | 0.0962826 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | DeCCaF | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 0.32 | 0 | 0.0151776 | 0.0137229 | 25 | 0 |
| 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | WorkerRates | 25 | [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24] | 1 | 0 | -1.64476 | 0.157558 | 25 | 0 |

Signed absolute/relative utility and individual fairness differences: submission/processed/paired_tradeoffs.csv. These are descriptive paired results, not formal significance tests.



## EO reliability

| experiment | alert_rate | lambda | grouping | capacity_regime | batch_size | experts | method | n | pearson | spearman | total_batches | excluded_batches | exclusion_reasons | correlation_status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 104 | 0.23385 | 0.186081 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | FR | 104 | NA | NA | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | insufficient batches or constant input |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | 104 | 0.0907542 | 0.130086 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | 104 | 0.0671516 | 0.103997 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | OC | 104 | NA | NA | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | insufficient batches or constant input |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | OvA | 104 | 0.221798 | 0.0984763 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | Random | 104 | 0.186854 | 0.146805 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.0114 | age | balanced | 1000 | 25 | WorkerRates | 104 | 0.242179 | 0.245823 | 109 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 111 | 0.0742503 | 0.0922429 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | FR | 111 | NA | NA | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | insufficient batches or constant input |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | 111 | -0.0807451 | 0.0562654 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 111 | 0.0121808 | 0.177439 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | OC | 111 | 0.547121 | 0.194538 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | OvA | 111 | -0.0621583 | -0.0797562 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | Random | 111 | 0.098038 | 0.0942875 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.057 | age | balanced | 1000 | 25 | WorkerRates | 111 | 0.0664325 | 0.025509 | 116 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 117 | 0.203178 | 0.120855 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | FR | 117 | NA | NA | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | insufficient batches or constant input |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | 117 | -0.0561223 | -0.18921 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | 117 | 0.0262088 | -0.015252 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | OC | 117 | 0.462658 | 0.484722 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | OvA | 117 | 0.303904 | 0.235123 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | Random | 117 | 0.0845188 | 0.118697 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.05 | 0.285 | age | balanced | 1000 | 25 | WorkerRates | 117 | 0.165202 | 0.188306 | 123 | 6 | {"fewer than two expected-mass-eligible groups": 6} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | DeCCaF | 307 | 0.026893 | 0.0170067 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | FR | 307 | NA | NA | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | insufficient batches or constant input |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.02 | 307 | 0.0113107 | 0.0278492 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | FairDefer-0.05 | 307 | 0.0231649 | 0.0181607 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | OC | 307 | 0.139499 | 0.146337 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | OvA | 307 | 0.0718545 | 0.0284569 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | Random | 307 | 0.161969 | 0.144983 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.0114 | age | balanced | 1000 | 25 | WorkerRates | 307 | 0.033872 | 0.0389637 | 315 | 8 | {"fewer than two expected-mass-eligible groups": 8} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | DeCCaF | 315 | -0.0129699 | -0.00565206 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | FR | 315 | NA | NA | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | insufficient batches or constant input |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.02 | 315 | -0.154372 | -0.0366167 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | FairDefer-0.05 | 315 | -0.0351845 | -0.031545 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | OC | 315 | 0.150747 | 0.146807 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | OvA | 315 | -0.0172906 | -0.00387656 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | Random | 315 | 0.0830637 | 0.0961124 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.057 | age | balanced | 1000 | 25 | WorkerRates | 315 | 0.146566 | 0.103584 | 319 | 4 | {"fewer than two expected-mass-eligible groups": 4} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | DeCCaF | 323 | 0.217224 | 0.219925 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | FR | 323 | NA | NA | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | insufficient batches or constant input |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.02 | 323 | -0.0414638 | -0.0383784 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | FairDefer-0.05 | 323 | 0.0434691 | 0.0500678 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | OC | 323 | 0.485604 | 0.440148 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | OvA | 323 | 0.192371 | 0.193767 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | Random | 323 | 0.0737675 | -0.010524 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |
| main | 0.15 | 0.285 | age | balanced | 1000 | 25 | WorkerRates | 323 | 0.253784 | 0.262169 | 328 | 5 | {"fewer than two expected-mass-eligible groups": 5} | defined |

{"eligible_batches": 10216, "excluded_batches": 264, "exclusion_reasons": {"fewer than two expected-mass-eligible groups": 264}, "total_batches": 10480}

No pooling, redefinition, filtering or recalibration was introduced. All eligible and excluded batch records and reasons are retained in eo_scatter_source.csv; positive counts/masses in audit/prediction_validation/eo_group_counts_mass.csv. Weak batchwise proxy prediction is distinct from mean realised EO reduction. The original closely-tracks claim is CONTRADICTED.



## Calibration

| level | alert_rate | lambda | experts | grouping | scope | group | trials | sample_n_min | sample_n_max | ece_mean | ece_ci95_half | ece_n | ece_missing_n | brier_mean | brier_ci95_half | brier_n | brier_missing_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| group | 0.05 | 0.0114 | 25 | age | alerts | 0 | 25 | 2308 | 2832 | 0.0369904 | 0.00279853 | 25 | 0 | 0.131894 | 0.00135448 | 25 | 0 |
| group | 0.05 | 0.0114 | 25 | age | alerts | 1 | 25 | 1280 | 1413 | 0.0579166 | 0.00219075 | 25 | 0 | 0.1521 | 0.00120641 | 25 | 0 |
| group | 0.05 | 0.0114 | 25 | age | all_test | 0 | 25 | 84176 | 84176 | 0.00266175 | 0.000167771 | 25 | 0 | 0.0107585 | 9.69768e-06 | 25 | 0 |
| group | 0.05 | 0.0114 | 25 | age | all_test | 1 | 25 | 12667 | 12667 | 0.0082105 | 0.000313465 | 25 | 0 | 0.0269476 | 5.35315e-05 | 25 | 0 |
| group | 0.05 | 0.0114 | 25 | synthetic | alerts | 0 | 25 | 3237 | 3791 | 0.0423582 | 0.00269473 | 25 | 0 | 0.137975 | 0.00113893 | 25 | 0 |
| group | 0.05 | 0.0114 | 25 | synthetic | alerts | 1 | 25 | 376 | 464 | 0.0573943 | 0.00674611 | 25 | 0 | 0.146341 | 0.00536004 | 25 | 0 |
| group | 0.05 | 0.0114 | 25 | synthetic | all_test | 0 | 25 | 89975 | 90274 | 0.00327338 | 0.000189372 | 25 | 0 | 0.0126016 | 4.01239e-05 | 25 | 0 |
| group | 0.05 | 0.0114 | 25 | synthetic | all_test | 1 | 25 | 6569 | 6868 | 0.00472658 | 0.000634641 | 25 | 0 | 0.0165528 | 0.000493387 | 25 | 0 |
| group | 0.05 | 0.057 | 25 | age | alerts | 0 | 25 | 2441 | 2858 | 0.0347377 | 0.00302602 | 25 | 0 | 0.130106 | 0.00120015 | 25 | 0 |
| group | 0.05 | 0.057 | 25 | age | alerts | 1 | 25 | 1289 | 1451 | 0.0572552 | 0.00346674 | 25 | 0 | 0.149191 | 0.00173267 | 25 | 0 |
| group | 0.05 | 0.057 | 25 | age | all_test | 0 | 25 | 84176 | 84176 | 0.002475 | 0.000160395 | 25 | 0 | 0.0107493 | 9.805e-06 | 25 | 0 |
| group | 0.05 | 0.057 | 25 | age | all_test | 1 | 25 | 12667 | 12667 | 0.00837044 | 0.000453429 | 25 | 0 | 0.0268537 | 7.49856e-05 | 25 | 0 |
| group | 0.05 | 0.057 | 25 | synthetic | alerts | 0 | 25 | 3350 | 3868 | 0.0406405 | 0.00319135 | 25 | 0 | 0.13577 | 0.00144573 | 25 | 0 |
| group | 0.05 | 0.057 | 25 | synthetic | alerts | 1 | 25 | 381 | 446 | 0.0565412 | 0.00667399 | 25 | 0 | 0.143842 | 0.00522365 | 25 | 0 |
| group | 0.05 | 0.057 | 25 | synthetic | all_test | 0 | 25 | 89975 | 90274 | 0.003133 | 0.000201921 | 25 | 0 | 0.0125829 | 4.65805e-05 | 25 | 0 |
| group | 0.05 | 0.057 | 25 | synthetic | all_test | 1 | 25 | 6569 | 6868 | 0.00464238 | 0.000590781 | 25 | 0 | 0.0165122 | 0.000492482 | 25 | 0 |
| group | 0.05 | 0.285 | 25 | age | alerts | 0 | 25 | 2539 | 2952 | 0.0360515 | 0.0016288 | 25 | 0 | 0.127896 | 0.000999384 | 25 | 0 |
| group | 0.05 | 0.285 | 25 | age | alerts | 1 | 25 | 1292 | 1461 | 0.0597185 | 0.00235377 | 25 | 0 | 0.148857 | 0.00150433 | 25 | 0 |
| group | 0.05 | 0.285 | 25 | age | all_test | 0 | 25 | 84176 | 84176 | 0.00224268 | 0.000126167 | 25 | 0 | 0.0107605 | 7.69207e-06 | 25 | 0 |
| group | 0.05 | 0.285 | 25 | age | all_test | 1 | 25 | 12667 | 12667 | 0.00850799 | 0.000292152 | 25 | 0 | 0.0267581 | 5.76214e-05 | 25 | 0 |
| group | 0.05 | 0.285 | 25 | synthetic | alerts | 0 | 25 | 3407 | 3971 | 0.0414697 | 0.00182564 | 25 | 0 | 0.133894 | 0.00116473 | 25 | 0 |
| group | 0.05 | 0.285 | 25 | synthetic | alerts | 1 | 25 | 367 | 446 | 0.0600087 | 0.00660196 | 25 | 0 | 0.143865 | 0.00541445 | 25 | 0 |
| group | 0.05 | 0.285 | 25 | synthetic | all_test | 0 | 25 | 89975 | 90274 | 0.00291122 | 0.000145277 | 25 | 0 | 0.0125804 | 3.75665e-05 | 25 | 0 |
| group | 0.05 | 0.285 | 25 | synthetic | all_test | 1 | 25 | 6569 | 6868 | 0.0046793 | 0.000607272 | 25 | 0 | 0.0165063 | 0.000507479 | 25 | 0 |
| group | 0.15 | 0.0114 | 25 | age | alerts | 0 | 25 | 8057 | 9197 | 0.0169258 | 0.0013843 | 25 | 0 | 0.0670799 | 0.00067844 | 25 | 0 |
| group | 0.15 | 0.0114 | 25 | age | alerts | 1 | 25 | 3186 | 3411 | 0.02759 | 0.00108493 | 25 | 0 | 0.085521 | 0.000481715 | 25 | 0 |
| group | 0.15 | 0.0114 | 25 | age | all_test | 0 | 25 | 84176 | 84176 | 0.00266175 | 0.000167771 | 25 | 0 | 0.0107585 | 9.69768e-06 | 25 | 0 |
| group | 0.15 | 0.0114 | 25 | age | all_test | 1 | 25 | 12667 | 12667 | 0.0082105 | 0.000313465 | 25 | 0 | 0.0269476 | 5.35315e-05 | 25 | 0 |
| group | 0.15 | 0.0114 | 25 | synthetic | alerts | 0 | 25 | 10189 | 11384 | 0.0191437 | 0.00128953 | 25 | 0 | 0.0714799 | 0.000600428 | 25 | 0 |
| group | 0.15 | 0.0114 | 25 | synthetic | alerts | 1 | 25 | 1059 | 1172 | 0.0260585 | 0.00352546 | 25 | 0 | 0.0790569 | 0.00278062 | 25 | 0 |
| group | 0.15 | 0.0114 | 25 | synthetic | all_test | 0 | 25 | 89975 | 90274 | 0.00327338 | 0.000189372 | 25 | 0 | 0.0126016 | 4.01239e-05 | 25 | 0 |
| group | 0.15 | 0.0114 | 25 | synthetic | all_test | 1 | 25 | 6569 | 6868 | 0.00472658 | 0.000634641 | 25 | 0 | 0.0165528 | 0.000493387 | 25 | 0 |
| group | 0.15 | 0.057 | 25 | age | alerts | 0 | 25 | 8307 | 9368 | 0.0169405 | 0.00133908 | 25 | 0 | 0.0660053 | 0.000650357 | 25 | 0 |
| group | 0.15 | 0.057 | 25 | age | alerts | 1 | 25 | 3197 | 3505 | 0.028872 | 0.00169778 | 25 | 0 | 0.0843613 | 0.000682441 | 25 | 0 |
| group | 0.15 | 0.057 | 25 | age | all_test | 0 | 25 | 84176 | 84176 | 0.002475 | 0.000160395 | 25 | 0 | 0.0107493 | 9.805e-06 | 25 | 0 |
| group | 0.15 | 0.057 | 25 | age | all_test | 1 | 25 | 12667 | 12667 | 0.00837044 | 0.000453429 | 25 | 0 | 0.0268537 | 7.49856e-05 | 25 | 0 |
| group | 0.15 | 0.057 | 25 | synthetic | alerts | 0 | 25 | 10447 | 11743 | 0.0194934 | 0.00145524 | 25 | 0 | 0.0703485 | 0.000720726 | 25 | 0 |
| group | 0.15 | 0.057 | 25 | synthetic | alerts | 1 | 25 | 1057 | 1186 | 0.0268843 | 0.0034633 | 25 | 0 | 0.0782819 | 0.00275981 | 25 | 0 |
| group | 0.15 | 0.057 | 25 | synthetic | all_test | 0 | 25 | 89975 | 90274 | 0.003133 | 0.000201921 | 25 | 0 | 0.0125829 | 4.65805e-05 | 25 | 0 |
| group | 0.15 | 0.057 | 25 | synthetic | all_test | 1 | 25 | 6569 | 6868 | 0.00464238 | 0.000590781 | 25 | 0 | 0.0165122 | 0.000492482 | 25 | 0 |
| group | 0.15 | 0.285 | 25 | age | alerts | 0 | 25 | 8668 | 9744 | 0.0173545 | 0.000845881 | 25 | 0 | 0.0643326 | 0.000475276 | 25 | 0 |
| group | 0.15 | 0.285 | 25 | age | alerts | 1 | 25 | 3221 | 3566 | 0.029496 | 0.00101901 | 25 | 0 | 0.0828242 | 0.000778658 | 25 | 0 |
| group | 0.15 | 0.285 | 25 | age | all_test | 0 | 25 | 84176 | 84176 | 0.00224268 | 0.000126167 | 25 | 0 | 0.0107605 | 7.69207e-06 | 25 | 0 |
| group | 0.15 | 0.285 | 25 | age | all_test | 1 | 25 | 12667 | 12667 | 0.00850799 | 0.000292152 | 25 | 0 | 0.0267581 | 5.76214e-05 | 25 | 0 |
| group | 0.15 | 0.285 | 25 | synthetic | alerts | 0 | 25 | 10728 | 12139 | 0.0197196 | 0.000820969 | 25 | 0 | 0.0686517 | 0.000536301 | 25 | 0 |
| group | 0.15 | 0.285 | 25 | synthetic | alerts | 1 | 25 | 1058 | 1212 | 0.0275826 | 0.00325027 | 25 | 0 | 0.0763433 | 0.00283278 | 25 | 0 |
| group | 0.15 | 0.285 | 25 | synthetic | all_test | 0 | 25 | 89975 | 90274 | 0.00291122 | 0.000145277 | 25 | 0 | 0.0125804 | 3.75665e-05 | 25 | 0 |
| group | 0.15 | 0.285 | 25 | synthetic | all_test | 1 | 25 | 6569 | 6868 | 0.0046793 | 0.000607272 | 25 | 0 | 0.0165063 | 0.000507479 | 25 | 0 |
| overall | 0.05 | 0.0114 | 25 | NA | alerts | NA | 25 | 3638 | 4228 | 0.0431572 | 0.00264886 | 25 | 0 | 0.138834 | 0.00122709 | 25 | 0 |
| overall | 0.05 | 0.0114 | 25 | NA | all_test | NA | 25 | 96843 | 96843 | NA | NA | 0 | 25 | 0.012876 | 1.47395e-05 | 25 | 0 |
| overall | 0.05 | 0.057 | 25 | NA | alerts | NA | 25 | 3744 | 4280 | 0.0413741 | 0.00301373 | 25 | 0 | 0.136598 | 0.00125342 | 25 | 0 |
| overall | 0.05 | 0.057 | 25 | NA | all_test | NA | 25 | 96843 | 96843 | NA | NA | 0 | 25 | 0.0128557 | 1.75046e-05 | 25 | 0 |
| overall | 0.05 | 0.285 | 25 | NA | alerts | NA | 25 | 3831 | 4396 | 0.0425007 | 0.00167426 | 25 | 0 | 0.134876 | 0.00101036 | 25 | 0 |
| overall | 0.05 | 0.285 | 25 | NA | all_test | NA | 25 | 96843 | 96843 | NA | NA | 0 | 25 | 0.012853 | 1.27439e-05 | 25 | 0 |
| overall | 0.15 | 0.0114 | 25 | NA | alerts | NA | 25 | 11258 | 12528 | 0.0195336 | 0.00131118 | 25 | 0 | 0.0721707 | 0.000622904 | 25 | 0 |
| overall | 0.15 | 0.0114 | 25 | NA | all_test | NA | 25 | 96843 | 96843 | NA | NA | 0 | 25 | 0.012876 | 1.47395e-05 | 25 | 0 |
| overall | 0.15 | 0.057 | 25 | NA | alerts | NA | 25 | 11504 | 12873 | 0.0198936 | 0.00139713 | 25 | 0 | 0.0710683 | 0.000641129 | 25 | 0 |
| overall | 0.15 | 0.057 | 25 | NA | all_test | NA | 25 | 96843 | 96843 | NA | NA | 0 | 25 | 0.0128557 | 1.75046e-05 | 25 | 0 |
| overall | 0.15 | 0.285 | 25 | NA | alerts | NA | 25 | 11889 | 13310 | 0.0201698 | 0.000817027 | 25 | 0 | 0.0693397 | 0.000518894 | 25 | 0 |
| overall | 0.15 | 0.285 | 25 | NA | all_test | NA | 25 | 96843 | 96843 | NA | NA | 0 | 25 | 0.012853 | 1.27439e-05 | 25 | 0 |

Ten equal-width bins; frozen month-6 calibration. Overall whole-test ECE: Not available from retained frozen outputs. Group ECEs are not averaged. Whole-test Brier is reconstructed additively; overall alerted ECE is available. All 25 trial values retained in audit/prediction_validation/.



## Solver audit

| experiment | routing_solves | optimal | feasible_not_proven_optimal | unknown_without_incumbent | infeasible | model_invalid | other_status | timed_out_by_runtime_rule | termination_reason_unknown | runtime_median | runtime_p95 | runtime_max | gap_median | gap_p95 | gap_max | gap_available_n | gap_unavailable_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ablation | 6550 | 6515 | 21 | 14 | 0 | 0 | 0 | 33 | 2 | 41.7812 | 189.278 | 300.966 | 0 | 0 | 0.255739 | 6536 | 14 |
| capacities | 5240 | 5179 | 61 | 0 | 0 | 0 | 0 | 59 | 2 | 25.9761 | 104.832 | 300.251 | 0 | 0 | 0.550529 | 5240 | 0 |
| groups | 5240 | 5217 | 23 | 0 | 0 | 0 | 0 | 23 | 0 | 36.0777 | 130.962 | 300.173 | 0 | 0 | 0.255739 | 5240 | 0 |
| main | 5240 | 5200 | 40 | 0 | 0 | 0 | 0 | 40 | 0 | 25.991 | 91.3259 | 300.142 | 0 | 0 | 0.255739 | 5240 | 0 |
| scalability | 500 | 459 | 41 | 0 | 0 | 0 | 0 | 40 | 1 | 4.05054 | 300.006 | 300.176 | 0 | 0.280954 | 0.565183 | 500 | 0 |
| all included | 22770 | 22570 | 186 | 14 | 0 | 0 | 0 | 195 | 5 | 36.1889 | 157.352 | 300.966 | 0 | 0 | 0.565183 | 22756 | 14 |

Time-limit flags follow the already recorded runtime rule and overlap status counts; exact nonoptimal termination causes were not saved. Runtime summaries include failed solves. OPTIMAL and FEASIBLE remain separate.



## Slack and continuous tolerance

| experiment | alert_rate | lambda | method | grouping | capacity_regime | batch_size | experts | constraint | nominal_tolerance | batch_records | feasible_batches | failed_batches | positive_slack_batches | positive_slack_fraction | slack_mean | slack_median | slack_max | continuous_tolerance_exceedances | continuous_excess_max |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ablation | 0.05 | 0.0114 | All | age | balanced | 1000 | 25 | def | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.0114 | All | age | balanced | 1000 | 25 | cost | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.0114 | Only Cost | age | balanced | 1000 | 25 | cost | 0.02 | 109 | 108 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.0114 | Only Def | age | balanced | 1000 | 25 | def | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.057 | All | age | balanced | 1000 | 25 | def | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.057 | All | age | balanced | 1000 | 25 | cost | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.057 | Only Cost | age | balanced | 1000 | 25 | cost | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.057 | Only Def | age | balanced | 1000 | 25 | def | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.285 | All | age | balanced | 1000 | 25 | def | 0.02 | 123 | 118 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| ablation | 0.05 | 0.285 | All | age | balanced | 1000 | 25 | cost | 0.02 | 123 | 118 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.285 | Only Cost | age | balanced | 1000 | 25 | cost | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.05 | 0.285 | Only Def | age | balanced | 1000 | 25 | def | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| ablation | 0.15 | 0.0114 | All | age | balanced | 1000 | 25 | def | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| ablation | 0.15 | 0.0114 | All | age | balanced | 1000 | 25 | cost | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.15 | 0.0114 | Only Cost | age | balanced | 1000 | 25 | cost | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.15 | 0.0114 | Only Def | age | balanced | 1000 | 25 | def | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| ablation | 0.15 | 0.057 | All | age | balanced | 1000 | 25 | def | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| ablation | 0.15 | 0.057 | All | age | balanced | 1000 | 25 | cost | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.15 | 0.057 | Only Cost | age | balanced | 1000 | 25 | cost | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.15 | 0.057 | Only Def | age | balanced | 1000 | 25 | def | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| ablation | 0.15 | 0.285 | All | age | balanced | 1000 | 25 | def | 0.02 | 328 | 322 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| ablation | 0.15 | 0.285 | All | age | balanced | 1000 | 25 | cost | 0.02 | 328 | 322 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.15 | 0.285 | Only Cost | age | balanced | 1000 | 25 | cost | 0.02 | 328 | 326 | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| ablation | 0.15 | 0.285 | Only Def | age | balanced | 1000 | 25 | def | 0.02 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.05 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.05 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.05 | 0.0114 | FairDefer-0.05 | age | skewed | 1000 | 25 | eo | 0.05 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.05 | 0.0114 | FairDefer-0.05 | age | skewed | 1000 | 25 | def | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.05 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.05 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.05 | 0.057 | FairDefer-0.05 | age | skewed | 1000 | 25 | eo | 0.05 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.05 | 0.057 | FairDefer-0.05 | age | skewed | 1000 | 25 | def | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.05 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 1.22708e-05 |
| capacities | 0.05 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.05 | 0.285 | FairDefer-0.05 | age | skewed | 1000 | 25 | eo | 0.05 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 4.18328e-05 |
| capacities | 0.05 | 0.285 | FairDefer-0.05 | age | skewed | 1000 | 25 | def | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.15 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.15 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.15 | 0.0114 | FairDefer-0.05 | age | skewed | 1000 | 25 | eo | 0.05 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| capacities | 0.15 | 0.0114 | FairDefer-0.05 | age | skewed | 1000 | 25 | def | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 4.8764e-05 |
| capacities | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.15 | 0.057 | FairDefer-0.05 | age | skewed | 1000 | 25 | eo | 0.05 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 14 | 4.02957e-05 |
| capacities | 0.15 | 0.057 | FairDefer-0.05 | age | skewed | 1000 | 25 | def | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.15 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 39 | 5.79404e-05 |
| capacities | 0.15 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| capacities | 0.15 | 0.285 | FairDefer-0.05 | age | skewed | 1000 | 25 | eo | 0.05 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 36 | 6.78205e-05 |
| capacities | 0.15 | 0.285 | FairDefer-0.05 | age | skewed | 1000 | 25 | def | 0.02 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.05 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.05 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.05 | 0.0114 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | eo | 0.05 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.05 | 0.0114 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | def | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.05 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.05 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.05 | 0.057 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | eo | 0.05 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.05 | 0.057 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | def | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.05 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 1.22708e-05 |
| groups | 0.05 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.05 | 0.285 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | eo | 0.05 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2.40311e-05 |
| groups | 0.05 | 0.285 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | def | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.15 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.15 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.15 | 0.0114 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | eo | 0.05 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.15 | 0.0114 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | def | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 4.8764e-05 |
| groups | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.15 | 0.057 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | eo | 0.05 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| groups | 0.15 | 0.057 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | def | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.15 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 39 | 5.79404e-05 |
| groups | 0.15 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| groups | 0.15 | 0.285 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | eo | 0.05 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 3.19011e-05 |
| groups | 0.15 | 0.285 | FairDefer-0.05 | synthetic | balanced | 1000 | 25 | def | 0.02 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| main | 0.05 | 0.0114 | FairDefer-0.02 | age | balanced | 1000 | 25 | eo | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main | 0.05 | 0.0114 | FairDefer-0.02 | age | balanced | 1000 | 25 | def | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main | 0.05 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main | 0.05 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 109 | 109 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main | 0.05 | 0.057 | FairDefer-0.02 | age | balanced | 1000 | 25 | eo | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 9 | 1.12071e-05 |
| main | 0.05 | 0.057 | FairDefer-0.02 | age | balanced | 1000 | 25 | def | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main | 0.05 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main | 0.05 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 116 | 116 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main | 0.05 | 0.285 | FairDefer-0.02 | age | balanced | 1000 | 25 | eo | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 16 | 2.36125e-05 |
| main | 0.05 | 0.285 | FairDefer-0.02 | age | balanced | 1000 | 25 | def | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| main | 0.05 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 1.22708e-05 |
| main | 0.05 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 123 | 123 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| main | 0.15 | 0.0114 | FairDefer-0.02 | age | balanced | 1000 | 25 | eo | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 4.72481e-05 |
| main | 0.15 | 0.0114 | FairDefer-0.02 | age | balanced | 1000 | 25 | def | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| main | 0.15 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| main | 0.15 | 0.0114 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 315 | 315 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| main | 0.15 | 0.057 | FairDefer-0.02 | age | balanced | 1000 | 25 | eo | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 82 | 6.14098e-05 |
| main | 0.15 | 0.057 | FairDefer-0.02 | age | balanced | 1000 | 25 | def | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| main | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 12 | 4.8764e-05 |
| main | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 319 | 319 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| main | 0.15 | 0.285 | FairDefer-0.02 | age | balanced | 1000 | 25 | eo | 0.02 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 92 | 8.83666e-05 |
| main | 0.15 | 0.285 | FairDefer-0.02 | age | balanced | 1000 | 25 | def | 0.02 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| main | 0.15 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 39 | 5.79404e-05 |
| main | 0.15 | 0.285 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 328 | 328 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 50 | 5 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 50 | 5 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 50 | 10 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 50 | 10 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 50 | 25 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 50 | 25 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 50 | 50 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 50 | 50 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 100 | 5 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 100 | 5 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 100 | 10 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 100 | 10 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 100 | 25 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 100 | 25 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 100 | 50 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 100 | 50 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 200 | 5 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 200 | 5 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 200 | 10 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 200 | 10 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 200 | 25 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 200 | 25 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.73472e-17 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 200 | 50 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 200 | 50 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 500 | 5 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 4.31939e-05 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 500 | 5 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 500 | 10 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 500 | 10 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 500 | 25 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 6.1904e-05 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 500 | 25 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 500 | 50 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 500 | 50 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 5 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 5 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 10 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 3 | 3.00382e-05 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 10 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 25 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 50 | eo | 0.05 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 5 | 3.79279e-05 |
| scalability | 0.15 | 0.057 | FairDefer-0.05 | age | balanced | 1000 | 50 | def | 0.02 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Main FairDefer has no positive slack; its 257 expected-EO excesses are within saved integer-rounding bounds (see original main audit). Neither zero slack nor an integer feasible solution guarantees exact continuous or realised fairness. Nominal tolerance, slack, continuous excess and realised gaps are separate fields.



## Ablation, group and capacity sensitivity

| experiment | alert_rate | lambda | grouping | capacity_regime | method | trials_complete | cost_per100_mean | cost_per100_ci95_half | cost_per100_n | delta_eo_mean | delta_eo_ci95_half | delta_eo_n | delta_def_mean | delta_def_ci95_half | delta_def_n | delta_cost_mean | delta_cost_ci95_half | delta_cost_n | delta_conc_mean | delta_conc_ci95_half | delta_conc_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ablation | 0.05 | 0.0114 | age | balanced | All | 25 | 0.942133 | 0.0363687 | 25 | 0.00764339 | 0.00298721 | 25 | 0.0229994 | 0.00310175 | 25 | 0.00139643 | 0.000484886 | 25 | 0.371445 | 0.0825158 | 25 |
| ablation | 0.05 | 0.0114 | age | balanced | DeCCaF | 25 | 0.949755 | 0.0381556 | 25 | 0.00782604 | 0.00319042 | 25 | 0.0689214 | 0.0250344 | 25 | 0.00126138 | 0.000457394 | 25 | 0.38298 | 0.0849596 | 25 |
| ablation | 0.05 | 0.0114 | age | balanced | Only Conc | 25 | 0.949755 | 0.0381556 | 25 | 0.00782604 | 0.00319042 | 25 | 0.068978 | 0.0250341 | 25 | 0.00126236 | 0.000457376 | 25 | 0.383018 | 0.0849447 | 25 |
| ablation | 0.05 | 0.0114 | age | balanced | Only Cost | 24 | 0.94837 | 0.0378316 | 24 | 0.00814501 | 0.00320478 | 24 | 0.071346 | 0.025676 | 24 | 0.00132323 | 0.000461785 | 24 | 0.388609 | 0.0912184 | 24 |
| ablation | 0.05 | 0.0114 | age | balanced | Only Def | 25 | 0.941285 | 0.0358498 | 25 | 0.00778909 | 0.00298669 | 25 | 0.0233354 | 0.00295972 | 25 | 0.00139671 | 0.000486597 | 25 | 0.372834 | 0.0831656 | 25 |
| ablation | 0.05 | 0.057 | age | balanced | All | 25 | 2.94776 | 0.122318 | 25 | 0.0343224 | 0.0096819 | 25 | 0.0247856 | 0.0029992 | 25 | 0.00456043 | 0.00149342 | 25 | 0.114654 | 0.00944275 | 25 |
| ablation | 0.05 | 0.057 | age | balanced | DeCCaF | 25 | 2.94145 | 0.123447 | 25 | 0.0379936 | 0.00953382 | 25 | 0.057675 | 0.0145605 | 25 | 0.00439574 | 0.00153286 | 25 | 0.115546 | 0.00957126 | 25 |
| ablation | 0.05 | 0.057 | age | balanced | Only Conc | 25 | 2.94497 | 0.123278 | 25 | 0.0383124 | 0.00979063 | 25 | 0.0577435 | 0.0145845 | 25 | 0.00450527 | 0.00154757 | 25 | 0.115676 | 0.00955967 | 25 |
| ablation | 0.05 | 0.057 | age | balanced | Only Cost | 25 | 2.93105 | 0.122662 | 25 | 0.0382376 | 0.009321 | 25 | 0.0579177 | 0.014492 | 25 | 0.00438732 | 0.0014875 | 25 | 0.11557 | 0.00946741 | 25 |
| ablation | 0.05 | 0.057 | age | balanced | Only Def | 25 | 2.93862 | 0.119555 | 25 | 0.0342869 | 0.00970512 | 25 | 0.0248236 | 0.00294652 | 25 | 0.00457611 | 0.00148126 | 25 | 0.114899 | 0.00944137 | 25 |
| ablation | 0.05 | 0.285 | age | balanced | All | 23 | 5.38784 | 0.236065 | 23 | 0.055933 | 0.0153925 | 23 | 0.0206673 | 0.00381431 | 23 | 0.00820017 | 0.00250604 | 23 | 0.101443 | 0.00629255 | 23 |
| ablation | 0.05 | 0.285 | age | balanced | DeCCaF | 25 | 5.46887 | 0.229191 | 25 | 0.061398 | 0.0144974 | 25 | 0.0401334 | 0.0142826 | 25 | 0.00829257 | 0.00264426 | 25 | 0.100585 | 0.00624233 | 25 |
| ablation | 0.05 | 0.285 | age | balanced | Only Conc | 25 | 5.46887 | 0.229191 | 25 | 0.061398 | 0.0144974 | 25 | 0.0401334 | 0.0142826 | 25 | 0.00829257 | 0.00264426 | 25 | 0.100585 | 0.00624233 | 25 |
| ablation | 0.05 | 0.285 | age | balanced | Only Cost | 25 | 5.46995 | 0.235232 | 25 | 0.0613218 | 0.0141642 | 25 | 0.0401115 | 0.0142462 | 25 | 0.00813807 | 0.00268518 | 25 | 0.100697 | 0.00623589 | 25 |
| ablation | 0.05 | 0.285 | age | balanced | Only Def | 25 | 5.46083 | 0.233979 | 25 | 0.0556924 | 0.0136796 | 25 | 0.0198605 | 0.00376667 | 25 | 0.00764431 | 0.00226746 | 25 | 0.100346 | 0.00604382 | 25 |
| ablation | 0.15 | 0.0114 | age | balanced | All | 25 | 0.746229 | 0.0346119 | 25 | 0.0187537 | 0.00606053 | 25 | 0.023346 | 0.00317603 | 25 | 0.00131907 | 0.000390796 | 25 | 0.160883 | 0.0144142 | 25 |
| ablation | 0.15 | 0.0114 | age | balanced | DeCCaF | 25 | 0.751059 | 0.0328309 | 25 | 0.0232876 | 0.00603244 | 25 | 0.0928029 | 0.0205486 | 25 | 0.00129945 | 0.000335392 | 25 | 0.165772 | 0.015382 | 25 |
| ablation | 0.15 | 0.0114 | age | balanced | Only Conc | 25 | 0.751563 | 0.0344344 | 25 | 0.022673 | 0.00585384 | 25 | 0.0925197 | 0.0205062 | 25 | 0.00126642 | 0.000322429 | 25 | 0.166152 | 0.0152861 | 25 |
| ablation | 0.15 | 0.0114 | age | balanced | Only Cost | 25 | 0.748209 | 0.0344119 | 25 | 0.0232177 | 0.00594176 | 25 | 0.0938621 | 0.0207373 | 25 | 0.00128436 | 0.000334893 | 25 | 0.16623 | 0.0152339 | 25 |
| ablation | 0.15 | 0.0114 | age | balanced | Only Def | 25 | 0.744551 | 0.0347838 | 25 | 0.018903 | 0.00619441 | 25 | 0.0233656 | 0.00315086 | 25 | 0.00134975 | 0.000396956 | 25 | 0.161193 | 0.014334 | 25 |
| ablation | 0.15 | 0.057 | age | balanced | All | 25 | 1.60824 | 0.0723533 | 25 | 0.040723 | 0.00855693 | 25 | 0.0183781 | 0.00289639 | 25 | 0.00181413 | 0.000545446 | 25 | 0.112235 | 0.00796581 | 25 |
| ablation | 0.15 | 0.057 | age | balanced | DeCCaF | 25 | 1.6008 | 0.0688794 | 25 | 0.0401801 | 0.00880539 | 25 | 0.0305841 | 0.00771163 | 25 | 0.00202268 | 0.000609102 | 25 | 0.11298 | 0.00820297 | 25 |
| ablation | 0.15 | 0.057 | age | balanced | Only Conc | 25 | 1.60047 | 0.0693731 | 25 | 0.0402921 | 0.00876742 | 25 | 0.0306213 | 0.00771714 | 25 | 0.002025 | 0.000608149 | 25 | 0.113009 | 0.00819974 | 25 |
| ablation | 0.15 | 0.057 | age | balanced | Only Cost | 25 | 1.60414 | 0.0711434 | 25 | 0.0403171 | 0.00809152 | 25 | 0.0307267 | 0.00768391 | 25 | 0.00192288 | 0.000592567 | 25 | 0.113022 | 0.00820129 | 25 |
| ablation | 0.15 | 0.057 | age | balanced | Only Def | 25 | 1.60952 | 0.0730065 | 25 | 0.0408976 | 0.00839547 | 25 | 0.0184686 | 0.00287225 | 25 | 0.00180869 | 0.000543622 | 25 | 0.112381 | 0.00798498 | 25 |
| ablation | 0.15 | 0.285 | age | balanced | All | 24 | 2.62519 | 0.129782 | 24 | 0.0646012 | 0.014072 | 24 | 0.0216957 | 0.00324127 | 24 | 0.00261899 | 0.0009372 | 24 | 0.126563 | 0.00666606 | 24 |
| ablation | 0.15 | 0.285 | age | balanced | DeCCaF | 25 | 2.61214 | 0.122972 | 25 | 0.0763012 | 0.0149372 | 25 | 0.0781241 | 0.0207014 | 25 | 0.00261794 | 0.000976391 | 25 | 0.122583 | 0.00628079 | 25 |
| ablation | 0.15 | 0.285 | age | balanced | Only Conc | 25 | 2.61297 | 0.123371 | 25 | 0.0758611 | 0.0147123 | 25 | 0.0781624 | 0.0206641 | 25 | 0.00256157 | 0.000982625 | 25 | 0.122586 | 0.00629324 | 25 |
| ablation | 0.15 | 0.285 | age | balanced | Only Cost | 24 | 2.62793 | 0.124677 | 24 | 0.0764473 | 0.0150393 | 24 | 0.0751453 | 0.0205912 | 24 | 0.00268668 | 0.000953369 | 24 | 0.122637 | 0.00662894 | 24 |
| ablation | 0.15 | 0.285 | age | balanced | Only Def | 25 | 2.61506 | 0.124697 | 25 | 0.0634685 | 0.0138084 | 25 | 0.0219428 | 0.00310898 | 25 | 0.00269202 | 0.000890614 | 25 | 0.1264 | 0.00650337 | 25 |
| capacities | 0.05 | 0.0114 | age | balanced | DeCCaF | 25 | 0.949755 | 0.0381556 | 25 | 0.00782604 | 0.00319042 | 25 | 0.0688772 | 0.0250315 | 25 | 0.00126189 | 0.000457679 | 25 | 0.38308 | 0.0850534 | 25 |
| capacities | 0.05 | 0.0114 | age | balanced | FairDefer-0.05 | 25 | 0.941224 | 0.0358399 | 25 | 0.00802606 | 0.00294174 | 25 | 0.023041 | 0.0030992 | 25 | 0.00146998 | 0.000480226 | 25 | 0.372164 | 0.0823168 | 25 |
| capacities | 0.05 | 0.0114 | age | skewed | DeCCaF | 25 | 0.964487 | 0.0448113 | 25 | 0.00832624 | 0.00369945 | 25 | 0.063906 | 0.0243616 | 25 | 0.00145031 | 0.000508546 | 25 | 0.410923 | 0.0738503 | 25 |
| capacities | 0.05 | 0.0114 | age | skewed | FairDefer-0.05 | 25 | 0.957662 | 0.0391222 | 25 | 0.00717884 | 0.00310856 | 25 | 0.0216333 | 0.00370234 | 25 | 0.0013393 | 0.000491438 | 25 | 0.389961 | 0.0716445 | 25 |
| capacities | 0.05 | 0.057 | age | balanced | DeCCaF | 25 | 2.94145 | 0.123447 | 25 | 0.0379936 | 0.00953382 | 25 | 0.057675 | 0.0145605 | 25 | 0.00439574 | 0.00153286 | 25 | 0.115546 | 0.00957126 | 25 |
| capacities | 0.05 | 0.057 | age | balanced | FairDefer-0.05 | 25 | 2.94394 | 0.120594 | 25 | 0.0345595 | 0.00958893 | 25 | 0.0248393 | 0.00295989 | 25 | 0.00447097 | 0.00149233 | 25 | 0.114799 | 0.00943407 | 25 |
| capacities | 0.05 | 0.057 | age | skewed | DeCCaF | 25 | 3.02336 | 0.163366 | 25 | 0.0345819 | 0.00985374 | 25 | 0.0602851 | 0.0143092 | 25 | 0.00329721 | 0.00128401 | 25 | 0.171847 | 0.026126 | 25 |
| capacities | 0.05 | 0.057 | age | skewed | FairDefer-0.05 | 25 | 3.0276 | 0.16408 | 25 | 0.0285506 | 0.00846713 | 25 | 0.0248224 | 0.00289581 | 25 | 0.0033501 | 0.00124429 | 25 | 0.169626 | 0.024748 | 25 |
| capacities | 0.05 | 0.285 | age | balanced | DeCCaF | 25 | 5.46887 | 0.229191 | 25 | 0.061398 | 0.0144974 | 25 | 0.0401334 | 0.0142826 | 25 | 0.00829257 | 0.00264426 | 25 | 0.100585 | 0.00624233 | 25 |
| capacities | 0.05 | 0.285 | age | balanced | FairDefer-0.05 | 25 | 5.4793 | 0.231744 | 25 | 0.0516894 | 0.0130748 | 25 | 0.0188347 | 0.00356504 | 25 | 0.00735525 | 0.00244516 | 25 | 0.100107 | 0.00611065 | 25 |
| capacities | 0.05 | 0.285 | age | skewed | DeCCaF | 25 | 5.62086 | 0.300308 | 25 | 0.056336 | 0.0133052 | 25 | 0.0411057 | 0.0145717 | 25 | 0.00671417 | 0.00256624 | 25 | 0.148633 | 0.01748 | 25 |
| capacities | 0.05 | 0.285 | age | skewed | FairDefer-0.05 | 25 | 5.6263 | 0.292392 | 25 | 0.0449723 | 0.0128459 | 25 | 0.0189255 | 0.00382665 | 25 | 0.00638092 | 0.00225584 | 25 | 0.147824 | 0.0174829 | 25 |
| capacities | 0.15 | 0.0114 | age | balanced | DeCCaF | 25 | 0.751059 | 0.0328309 | 25 | 0.0232876 | 0.00603244 | 25 | 0.0928029 | 0.0205486 | 25 | 0.00129945 | 0.000335392 | 25 | 0.165772 | 0.015382 | 25 |
| capacities | 0.15 | 0.0114 | age | balanced | FairDefer-0.05 | 25 | 0.744764 | 0.0358193 | 25 | 0.0187836 | 0.00618856 | 25 | 0.0233087 | 0.00319202 | 25 | 0.00134234 | 0.000399759 | 25 | 0.161527 | 0.0143271 | 25 |
| capacities | 0.15 | 0.0114 | age | skewed | DeCCaF | 25 | 0.767548 | 0.0374553 | 25 | 0.02323 | 0.00496378 | 25 | 0.093315 | 0.0206521 | 25 | 0.00100283 | 0.00030221 | 25 | 0.168207 | 0.0190021 | 25 |
| capacities | 0.15 | 0.0114 | age | skewed | FairDefer-0.05 | 25 | 0.764794 | 0.0362286 | 25 | 0.0186929 | 0.00449193 | 25 | 0.0230419 | 0.00302291 | 25 | 0.000977643 | 0.000363715 | 25 | 0.164005 | 0.0165233 | 25 |
| capacities | 0.15 | 0.057 | age | balanced | DeCCaF | 25 | 1.6008 | 0.0688794 | 25 | 0.0401801 | 0.00880539 | 25 | 0.0305841 | 0.00771163 | 25 | 0.00202268 | 0.000609102 | 25 | 0.11298 | 0.00820297 | 25 |
| capacities | 0.15 | 0.057 | age | balanced | FairDefer-0.05 | 25 | 1.61187 | 0.0736805 | 25 | 0.0382843 | 0.00839296 | 25 | 0.0179816 | 0.00312243 | 25 | 0.00175332 | 0.000585021 | 25 | 0.112003 | 0.00806973 | 25 |
| capacities | 0.15 | 0.057 | age | skewed | DeCCaF | 25 | 1.70617 | 0.0778957 | 25 | 0.0460509 | 0.00993494 | 25 | 0.0331248 | 0.00834665 | 25 | 0.00196693 | 0.000539931 | 25 | 0.117364 | 0.00868895 | 25 |
| capacities | 0.15 | 0.057 | age | skewed | FairDefer-0.05 | 25 | 1.70767 | 0.0781182 | 25 | 0.0417889 | 0.00991136 | 25 | 0.017672 | 0.00325305 | 25 | 0.0020649 | 0.000540157 | 25 | 0.116212 | 0.008371 | 25 |
| capacities | 0.15 | 0.285 | age | balanced | DeCCaF | 25 | 2.61214 | 0.122972 | 25 | 0.0763012 | 0.0149372 | 25 | 0.0781241 | 0.0207014 | 25 | 0.00261794 | 0.000976391 | 25 | 0.122583 | 0.00628079 | 25 |
| capacities | 0.15 | 0.285 | age | balanced | FairDefer-0.05 | 25 | 2.62714 | 0.124789 | 25 | 0.0528063 | 0.0118022 | 25 | 0.0149771 | 0.00359573 | 25 | 0.00260008 | 0.000840912 | 25 | 0.125127 | 0.0064938 | 25 |
| capacities | 0.15 | 0.285 | age | skewed | DeCCaF | 25 | 2.79078 | 0.13032 | 25 | 0.0715226 | 0.0128697 | 25 | 0.0803082 | 0.0216762 | 25 | 0.00252493 | 0.000888206 | 25 | 0.125206 | 0.010121 | 25 |
| capacities | 0.15 | 0.285 | age | skewed | FairDefer-0.05 | 25 | 2.80161 | 0.125309 | 25 | 0.0470288 | 0.0107881 | 25 | 0.0144334 | 0.0031266 | 25 | 0.00279095 | 0.000946022 | 25 | 0.125048 | 0.0105742 | 25 |
| groups | 0.05 | 0.0114 | age | balanced | DeCCaF | 25 | 0.949755 | 0.0381556 | 25 | 0.00782604 | 0.00319042 | 25 | 0.0688622 | 0.0250306 | 25 | 0.00126189 | 0.000457679 | 25 | 0.383677 | 0.0856245 | 25 |
| groups | 0.05 | 0.0114 | age | balanced | FairDefer-0.05 | 25 | 0.941224 | 0.0358399 | 25 | 0.00802606 | 0.00294174 | 25 | 0.023041 | 0.0030992 | 25 | 0.00146998 | 0.000480226 | 25 | 0.372164 | 0.0823168 | 25 |
| groups | 0.05 | 0.0114 | synthetic | balanced | DeCCaF | 25 | 0.949733 | 0.0381464 | 25 | 0.0110329 | 0.00344385 | 25 | 0.0400659 | 0.0119231 | 25 | 0.00202443 | 0.000677158 | 25 | 0.33468 | 0.0634132 | 25 |
| groups | 0.05 | 0.0114 | synthetic | balanced | FairDefer-0.05 | 25 | 0.948187 | 0.0393477 | 25 | 0.0103202 | 0.00343982 | 25 | 0.0120733 | 0.00276849 | 25 | 0.00200852 | 0.000673585 | 25 | 0.329965 | 0.0670547 | 25 |
| groups | 0.05 | 0.057 | age | balanced | DeCCaF | 25 | 2.94145 | 0.123447 | 25 | 0.0379936 | 0.00953382 | 25 | 0.057675 | 0.0145605 | 25 | 0.00439574 | 0.00153286 | 25 | 0.115546 | 0.00957126 | 25 |
| groups | 0.05 | 0.057 | age | balanced | FairDefer-0.05 | 25 | 2.94388 | 0.12061 | 25 | 0.0345595 | 0.00958893 | 25 | 0.0248393 | 0.00295989 | 25 | 0.00447012 | 0.00149257 | 25 | 0.114799 | 0.00943407 | 25 |
| groups | 0.05 | 0.057 | synthetic | balanced | DeCCaF | 25 | 2.94145 | 0.123447 | 25 | 0.0338933 | 0.0101465 | 25 | 0.0271317 | 0.00720764 | 25 | 0.00622052 | 0.00189185 | 25 | 0.101562 | 0.0082442 | 25 |
| groups | 0.05 | 0.057 | synthetic | balanced | FairDefer-0.05 | 25 | 2.94429 | 0.125886 | 25 | 0.0313332 | 0.00985964 | 25 | 0.00823651 | 0.00209621 | 25 | 0.00618864 | 0.00178063 | 25 | 0.101713 | 0.00814132 | 25 |
| groups | 0.05 | 0.285 | age | balanced | DeCCaF | 25 | 5.46887 | 0.229191 | 25 | 0.061398 | 0.0144974 | 25 | 0.0401334 | 0.0142826 | 25 | 0.00829257 | 0.00264426 | 25 | 0.100585 | 0.00624233 | 25 |
| groups | 0.05 | 0.285 | age | balanced | FairDefer-0.05 | 25 | 5.4793 | 0.231744 | 25 | 0.0516894 | 0.0130748 | 25 | 0.0188347 | 0.00356504 | 25 | 0.00735525 | 0.00244516 | 25 | 0.100107 | 0.00611065 | 25 |
| groups | 0.05 | 0.285 | synthetic | balanced | DeCCaF | 25 | 5.46887 | 0.229191 | 25 | 0.0498528 | 0.0181522 | 25 | 0.0235851 | 0.00660822 | 25 | 0.0111488 | 0.0034066 | 25 | 0.0896113 | 0.00739838 | 25 |
| groups | 0.05 | 0.285 | synthetic | balanced | FairDefer-0.05 | 25 | 5.47269 | 0.235742 | 25 | 0.0549702 | 0.0165396 | 25 | 0.00799068 | 0.00215529 | 25 | 0.0110449 | 0.00351596 | 25 | 0.0894993 | 0.00701653 | 25 |
| groups | 0.15 | 0.0114 | age | balanced | DeCCaF | 25 | 0.751059 | 0.0328309 | 25 | 0.0232876 | 0.00603244 | 25 | 0.0928029 | 0.0205486 | 25 | 0.00129945 | 0.000335392 | 25 | 0.165772 | 0.015382 | 25 |
| groups | 0.15 | 0.0114 | age | balanced | FairDefer-0.05 | 25 | 0.744764 | 0.0358193 | 25 | 0.0187836 | 0.00618856 | 25 | 0.0233087 | 0.00319202 | 25 | 0.00134234 | 0.000399759 | 25 | 0.161527 | 0.0143271 | 25 |
| groups | 0.15 | 0.0114 | synthetic | balanced | DeCCaF | 25 | 0.751059 | 0.0328309 | 25 | 0.0158091 | 0.00532267 | 25 | 0.0397108 | 0.00829454 | 25 | 0.00135985 | 0.000450556 | 25 | 0.122024 | 0.00828895 | 25 |
| groups | 0.15 | 0.0114 | synthetic | balanced | FairDefer-0.05 | 25 | 0.745924 | 0.0346877 | 25 | 0.0147845 | 0.00480716 | 25 | 0.011759 | 0.00179914 | 25 | 0.00130325 | 0.000449186 | 25 | 0.124242 | 0.00912282 | 25 |
| groups | 0.15 | 0.057 | age | balanced | DeCCaF | 25 | 1.6008 | 0.0688794 | 25 | 0.0401801 | 0.00880539 | 25 | 0.0305841 | 0.00771163 | 25 | 0.00202268 | 0.000609102 | 25 | 0.11298 | 0.00820297 | 25 |
| groups | 0.15 | 0.057 | age | balanced | FairDefer-0.05 | 25 | 1.61152 | 0.0735599 | 25 | 0.0382259 | 0.00842899 | 25 | 0.0179789 | 0.00312109 | 25 | 0.0017572 | 0.000587256 | 25 | 0.112001 | 0.00806813 | 25 |
| groups | 0.15 | 0.057 | synthetic | balanced | DeCCaF | 25 | 1.6008 | 0.0688794 | 25 | 0.0288581 | 0.0104134 | 25 | 0.0138304 | 0.00391172 | 25 | 0.00305385 | 0.000748632 | 25 | 0.0853969 | 0.00555465 | 25 |
| groups | 0.15 | 0.057 | synthetic | balanced | FairDefer-0.05 | 25 | 1.60617 | 0.0738614 | 25 | 0.0281404 | 0.0105929 | 25 | 0.00722486 | 0.00165109 | 25 | 0.00301733 | 0.000771435 | 25 | 0.0849878 | 0.00546514 | 25 |
| groups | 0.15 | 0.285 | age | balanced | DeCCaF | 25 | 2.61214 | 0.122972 | 25 | 0.0763012 | 0.0149372 | 25 | 0.0781241 | 0.0207014 | 25 | 0.00261794 | 0.000976391 | 25 | 0.122583 | 0.00628079 | 25 |
| groups | 0.15 | 0.285 | age | balanced | FairDefer-0.05 | 25 | 2.62723 | 0.12478 | 25 | 0.0528063 | 0.0118022 | 25 | 0.0149859 | 0.00359678 | 25 | 0.00260136 | 0.00084045 | 25 | 0.125125 | 0.00649282 | 25 |
| groups | 0.15 | 0.285 | synthetic | balanced | DeCCaF | 25 | 2.61214 | 0.122972 | 25 | 0.0452603 | 0.010177 | 25 | 0.0394803 | 0.0121878 | 25 | 0.00398545 | 0.00115469 | 25 | 0.0969998 | 0.00611937 | 25 |
| groups | 0.15 | 0.285 | synthetic | balanced | FairDefer-0.05 | 25 | 2.62163 | 0.123336 | 25 | 0.0420765 | 0.0100991 | 25 | 0.00888268 | 0.00251668 | 25 | 0.00402458 | 0.00124567 | 25 | 0.0981722 | 0.00611689 | 25 |

Ablation All enables Def, Cost and Conc, not EO. Cost parity acts on expected cost, and the F2 denominator (all group alerts) differs from consultation concentration (human consultations). No guarantee of uniformly lower realised disparities follows.

Exact per-trial protected-group sizes/positive counts for both grouping definitions: submission/processed/group_sizes.csv. No regrouping or change to routing was performed to derive these descriptive counts.



## Capacity distribution and utilization

| alert_rate | lambda | capacity_regime | method | batches | total_capacity_min | total_capacity_max | utilization_mean | utilization_min | utilization_max | worker_capacity_min | worker_capacity_max |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | balanced | DeCCaF | 109 | 15 | 961 | 0.232164 | 0.047619 | 0.437045 | 0 | 50 |
| 0.05 | 0.0114 | balanced | FairDefer-0.05 | 109 | 15 | 961 | 0.231363 | 0.0364204 | 0.432882 | 0 | 50 |
| 0.05 | 0.0114 | skewed | DeCCaF | 109 | 15 | 961 | 0.212611 | 0.0301769 | 0.559834 | 0 | 386 |
| 0.05 | 0.0114 | skewed | FairDefer-0.05 | 109 | 15 | 961 | 0.210347 | 0.0270552 | 0.557752 | 0 | 386 |
| 0.05 | 0.057 | balanced | DeCCaF | 116 | 5 | 961 | 0.811439 | 0.646202 | 0.907388 | 0 | 50 |
| 0.05 | 0.057 | balanced | FairDefer-0.05 | 116 | 5 | 961 | 0.809632 | 0.6 | 0.907388 | 0 | 50 |
| 0.05 | 0.057 | skewed | DeCCaF | 116 | 5 | 961 | 0.803887 | 0.566077 | 1 | 0 | 386 |
| 0.05 | 0.057 | skewed | FairDefer-0.05 | 116 | 5 | 961 | 0.799636 | 0.566077 | 0.93007 | 0 | 386 |
| 0.05 | 0.285 | balanced | DeCCaF | 123 | 3 | 961 | 0.921114 | 0.666667 | 0.996622 | 0 | 50 |
| 0.05 | 0.285 | balanced | FairDefer-0.05 | 123 | 3 | 961 | 0.916856 | 0 | 0.996622 | 0 | 50 |
| 0.05 | 0.285 | skewed | DeCCaF | 123 | 3 | 961 | 0.904605 | 0.663677 | 1 | 0 | 386 |
| 0.05 | 0.285 | skewed | FairDefer-0.05 | 123 | 3 | 961 | 0.899741 | 0 | 1 | 0 | 386 |
| 0.15 | 0.0114 | balanced | DeCCaF | 315 | 5 | 961 | 0.637253 | 0.4 | 0.791667 | 0 | 51 |
| 0.15 | 0.0114 | balanced | FairDefer-0.05 | 315 | 5 | 961 | 0.636958 | 0.441207 | 0.790843 | 0 | 51 |
| 0.15 | 0.0114 | skewed | DeCCaF | 315 | 5 | 961 | 0.614413 | 0.325702 | 1 | 0 | 612 |
| 0.15 | 0.0114 | skewed | FairDefer-0.05 | 315 | 5 | 961 | 0.611604 | 0.324662 | 0.829344 | 0 | 612 |
| 0.15 | 0.057 | balanced | DeCCaF | 319 | 72 | 961 | 0.977439 | 0.909469 | 1 | 2 | 51 |
| 0.15 | 0.057 | balanced | FairDefer-0.05 | 319 | 72 | 961 | 0.976943 | 0.91051 | 1 | 2 | 51 |
| 0.15 | 0.057 | skewed | DeCCaF | 319 | 72 | 961 | 0.965648 | 0.676379 | 1 | 0 | 612 |
| 0.15 | 0.057 | skewed | FairDefer-0.05 | 319 | 72 | 961 | 0.964562 | 0.673257 | 1 | 0 | 612 |
| 0.15 | 0.285 | balanced | DeCCaF | 328 | 13 | 961 | 0.810319 | 0.648283 | 0.919875 | 0 | 51 |
| 0.15 | 0.285 | balanced | FairDefer-0.05 | 328 | 13 | 961 | 0.811817 | 0.538462 | 0.919875 | 0 | 51 |
| 0.15 | 0.285 | skewed | DeCCaF | 328 | 13 | 961 | 0.773428 | 0.381894 | 0.975026 | 0 | 612 |
| 0.15 | 0.285 | skewed | FairDefer-0.05 | 328 | 13 | 961 | 0.774561 | 0.379813 | 0.976067 | 0 | 612 |

Includes partial final batches; per-worker capacity/load records are preserved. Both regimes have the same frozen total budget floor(N*J/(J+1)); only its distribution differs.



## Dedicated scalability

| batch_size | experts | routing_solves | optimal | feasible_not_proven_optimal | unknown_without_incumbent | infeasible | model_invalid | other_status | timed_out_by_runtime_rule | termination_reason_unknown | runtime_median | runtime_p95 | runtime_max | gap_median | gap_p95 | gap_max | gap_available_n | gap_unavailable_n |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 50 | 5 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.0751676 | 0.204557 | 0.246375 | 0 | 0 | 0 | 25 | 0 |
| 50 | 10 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.121637 | 0.287905 | 0.330054 | 0 | 0 | 0 | 25 | 0 |
| 50 | 25 | 25 | 16 | 9 | 0 | 0 | 0 | 0 | 9 | 0 | 4.81435 | 300.009 | 300.016 | 0 | 0.263207 | 0.364632 | 25 | 0 |
| 50 | 50 | 25 | 0 | 25 | 0 | 0 | 0 | 0 | 24 | 1 | 300.006 | 300.025 | 300.176 | 0.447127 | 0.551681 | 0.565183 | 25 | 0 |
| 100 | 5 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.162631 | 0.261252 | 0.532116 | 0 | 0 | 0 | 25 | 0 |
| 100 | 10 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.305991 | 0.45695 | 0.616116 | 0 | 0 | 0 | 25 | 0 |
| 100 | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.626525 | 1.2585 | 1.86484 | 0 | 0 | 0 | 25 | 0 |
| 100 | 50 | 25 | 18 | 7 | 0 | 0 | 0 | 0 | 7 | 0 | 2.30708 | 300.015 | 300.088 | 0 | 0.239183 | 0.263662 | 25 | 0 |
| 200 | 5 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.499557 | 1.98358 | 3.44973 | 0 | 0 | 0 | 25 | 0 |
| 200 | 10 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.94107 | 2.73231 | 4.22646 | 0 | 0 | 0 | 25 | 0 |
| 200 | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1.91765 | 6.55879 | 7.44006 | 0 | 0 | 0 | 25 | 0 |
| 200 | 50 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4.41724 | 14.1608 | 35.1812 | 0 | 0 | 0 | 25 | 0 |
| 500 | 5 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 3.50817 | 8.79682 | 82.5632 | 0 | 0 | 0 | 25 | 0 |
| 500 | 10 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7.45497 | 8.71524 | 10.1547 | 0 | 0 | 0 | 25 | 0 |
| 500 | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 21.3362 | 31.9642 | 38.2771 | 0 | 0 | 0 | 25 | 0 |
| 500 | 50 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 52.1849 | 62.9565 | 67.5248 | 0 | 0 | 0 | 25 | 0 |
| 1000 | 5 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 12.8908 | 22.2028 | 45.7418 | 0 | 0 | 0 | 25 | 0 |
| 1000 | 10 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 23.4981 | 33.0968 | 36.2494 | 0 | 0 | 0 | 25 | 0 |
| 1000 | 25 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 61.9933 | 102.907 | 118.543 | 0 | 0 | 0 | 25 | 0 |
| 1000 | 50 | 25 | 25 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 123.448 | 183.364 | 186.691 | 0 | 0 | 0 | 25 | 0 |

Full unchanged 5-by-4 grid, 25 repetitions per cell, if admitted by the immutable time-budget decision. Measurements concern one batch per trial, nominal ar=.15, lambda=.057, and the frozen FairDefer .05 setting; no broader workload extrapolation.



## Limitations and pending publication gates

Synthetic experts; fixed BAF dataset and one final temporal month; correlated reused examples across trials; worker-model error and fairness-proxy assumptions; rounding; time-limited incumbents and UNKNOWN; unavailable whole-test overall ECE; retrospective leakage audit and schema label parsing. This report alone does not authorize a final paper. Claim audit, pre-seal full tests, submission evidence seal, manuscript consistency and post-update full tests remain mandatory.



## Provenance

Main manifest SHA256: 0836fe30f18d1e1731dc00c306cca4523c11fe9ed0652f049bab7845090c2d34. EO manifest SHA256: 1749a27084459b2a289cb0dd6ba22fbeb73d5612eb7dd7621f8a05d19cebd12e.

All phase raw seals and certificates are preserved; source/config hashes remain the original freeze. No main or EO evidence is overwritten. Derived-source hashes: submission/processed/sources.json.


## Submission scientific finalization

The included amended evidence is sealed; this is NOT completion of the original full study. Post-update full tests: 129 passed, 0 failed, 0 skipped. Deterministic aggregation/table/prose-fact/figure-source replay and sealed artifact checks passed. See submission_finalization.json and submission_consistency_postupdate.json. LaTeX packaging remains separate; submission_packaging.json records limitations.
