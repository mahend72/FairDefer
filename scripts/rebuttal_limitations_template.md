# Remaining limitations (not resolved by saved evidence)

None of the items below is promised as completed work in the rebuttal; each states what would be needed.

| # | Limitation | Why saved evidence cannot resolve it | What would be required |
|---|---|---|---|
| 1 | The direct F1+F2 arm (policy D) and F0-only / F0+F1 arms (B, F) were never solved. | Sealed run contains F1-only (`Only Def`) and Full (`FairDefer-0.02`) only. F2 is implied by capacity in {{f2_implied}} of {{f2_batches}} paired batches, so D and F1-only share a feasible set there, but D itself is unobserved. | Frozen `models/<scenario>/test_inputs.joblib` bundles (absent from all local checkouts) plus CP-SAT runs; `scripts/rebuttal_f0_ablation.py` is ready and tested on toy fixtures only. |
| 2 | One batch (trial {{x14_trial}}, `ar=0.05, lambda=0.285`, final 4-case batch) is not covered by the F2-implication argument. | Satisfaction of F2 by the saved assignments (violations: {{f2_viol}}) does not show F2 has no effect on the optimum. | A direct solve of the F0+F1 problem for that batch. Excluding the trial changes the regime estimate from n = 25 to n = {{x14_n}}. |
| 3 | The Full versus F1-only contrast is post hoc and uses two sealed experiments. | It was not a pre-specified comparison; no multiplicity adjustment across 6 regimes and several metrics. | A pre-registered ablation with F0 arms. |
| 4 | Finite-time solves: {{solves_FEASIBLE}} FEASIBLE and {{solves_UNKNOWN}} UNKNOWN solves overall; FEASIBLE incumbents have 90th-percentile gap {{feas_gap_p90}}. | OPTIMAL-only restriction reduces n to between {{opt_n_min}} and {{opt_n_max}} of 25 per regime, and trial-level exclusion is coarser than batch-level. | Longer time limits or a solver benchmark. |
| 5 | Redundant constraints can change CP-SAT's search path; among equally good optima the returned assignment may differ. | Only one solve per configuration is saved. | Repeated solves with different seeds. |
| 6 | F0 is the soft (slack-penalised) constraint. | No hard-F0 run exists; maximum recorded slack in the F1-only and Full trials is {{slack_max}}, so settings requiring slack are unexplored. | Hard-F0 and tighter-tolerance runs. |
| 7 | No MIP solver comparison. | Only CP-SAT was run. | Benchmark of the same 0-1 model in a MIP solver. No performance claim is made. |
| 8 | No external fair multi-expert baseline under identical hard capacities and restricted observations. | Adapting such a method changes its original setting (stated in the manuscript). | A defined adaptation protocol agreed in advance. |
| 9 | F2 has not been exercised where it binds. | Audit covers balanced capacity, age grouping, batch size 1000 and 25 experts only. | Skewed/small-batch/few-expert regimes with F2 audited. |
| 10 | Capacities, experts and the setting are synthetic; one dataset and one test month. | Intervals describe variation over 25 trials of models and simulated reviewers on shared examples. | Observed multi-reviewer data and further datasets. |
| 11 | Runtime comparisons across experiments are indicative only. | Identical DeCCaF configuration had median {{rt_med_deccaf}} s (main) versus {{rt_med_deccaf_abl}} s (ablation). | Controlled timing runs on a fixed machine. |
| 12 | The Full versus F1-only analysis uses the `eps_EO=.02` setting only. | The `eps_EO=.05` setting has no matching F1-only contrast analysed here. | Same pairing analysis for `.05` from sealed data (possible) or new runs. |
| 13 | Expected EO is not a reliable batch-level predictor of realised EO (manuscript). | This bounds what F0's expected constraint can promise: realised EO improvements are empirical, not guaranteed. | Not a gap to close; a stated scope limit. |
