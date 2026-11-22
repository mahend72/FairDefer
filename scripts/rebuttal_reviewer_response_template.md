# Draft response to the AAMAS 2027 reviewers (rebuttal deadline 24 November 2026)

> **Drafting notes (delete before submission).**
> 1. Mapping follows the original review comments (8hAz W1-W7; 6397; d4vh; Ln1K). Status tags: **[DONE-sealed]** answered by the sealed study;
>    **[DONE-post hoc]** answered by a post hoc re-analysis of sealed data (no new solver run); **[TEXT]** a text-only revision, not yet made;
>    **[OPEN]** not answered by any saved evidence; **[PENDING-T2]** to be filled from Terminal 2's verified bootstrap/calibration results.
> 2. "OE" (d4vh) does not occur in the manuscript source; the abbreviations present are EO, OC, FR, OvA and BAF. Confirm what d4vh meant.
>    The only figure in the source is the expected-versus-realised EO figure, taken here to be the reviewer's "Figure 1".
> 3. Every number is inserted from saved CSVs by `scripts/rebuttal_reviewer_response.py` and checked in `evidence_verification.md`.
>    The manuscript and sealed results are unchanged. No external fairness-aware baseline, tighter-capacity run, expert-misspecification run
>    or alternative solver has been evaluated, and none is claimed. Trim to the venue's length limit.

## Evidence used below

**E1. F0 beyond F1 (post hoc; Tables R1-R2 in the Appendix).** *F1-only* is the sealed ablation `Only Def` (deferral parity .02); *Full* is the sealed
`FairDefer-0.02` (F0 = F1 = .02, F2 = .7); DeCCaF is unconstrained. All use the same frozen predictions, expert decisions, batches, capacities and
seeds; 25 paired trials per regime. The Full-minus-F1-only realised EO difference has a 95% interval excluding zero in {{n_sig}} of 6 regimes
(`ar=0.05, lambda=0.285`: {{ec_eo_0.05_0.285}}; `ar=0.15, lambda=0.0114`: {{ec_eo_0.15_0.0114}}; `ar=0.15, lambda=0.057`: {{ec_eo_0.15_0.057}};
`ar=0.15, lambda=0.285`: {{ec_eo_0.15_0.285}}), i.e. reductions of {{ec_eo_sig_min}} to {{ec_eo_sig_max}} ({{ec_eo_sig_rel_min}}% to {{ec_eo_sig_rel_max}}% of the F1-only gap);
the smallest of these (`ar=0.15, lambda=0.0114`) is practically small. The other {{n_inc}} regimes are inconclusive (`ar=0.05, lambda=0.0114`: {{ec_eo_0.05_0.0114}};
`ar=0.05, lambda=0.057`: {{ec_eo_0.05_0.057}}). F1 is the main driver of deferral disparity (F1-only vs DeCCaF: interval excludes zero in {{ca_def_n_sig}} of 6 regimes;
Full vs F1-only: {{ec_def_n_sig}}). For EO, F1-only versus DeCCaF excludes zero in {{ca_eo_n_sig}} of 6 regimes, but accounts for only about {{f1share_0.05_0.285}}% and {{f1share_0.15_0.285}}% of the
Full-versus-DeCCaF reduction at `ar=0.05, lambda=0.285` and `ar=0.15, lambda=0.285` (ratios of means, descriptive). *Cost:* Full minus F1-only is {{ec_cost_min}} to {{ec_cost_max}} per 100 alerts
(at most {{ec_cost_rel_max}}% of F1-only cost); the interval excludes zero in {{ec_cost_n_sig}} of 6 regimes ({{ec_cost_max_regime}}: {{ec_cost_max_ci}}) and in {{opt_cost_n_sig}} under OPTIMAL-only.
*Post hoc sensitivity:* F2 is implied by expert capacity in {{f2_implied}} of {{f2_batches}} paired batches; the exception is the 4-case final batch of trial {{x14_trial}} at `ar=0.05, lambda=0.285`.
Excluding that trial gives n = {{x14_n}}, {{x14_eo}}. Restricting to trials in which every batch of both policies is OPTIMAL (n from {{opt_n_min}} to {{opt_n_max}} of 25) leaves {{opt_n_sig}} of 6 regimes excluding zero
(e.g. `ar=0.05, lambda=0.285`: n = {{x14opt_n}}, {{x14opt_eo}}).
*Caveats:* the contrast pairs two sealed experiments and was not pre-specified; there is no multiplicity adjustment; intervals describe variation over 25 trials on one test month with
simulated experts; F0 is the soft constraint with slack penalty; with F2 redundant by capacity the contrast isolates F0's increment over F1 up to solver tie-breaking, which is not the same as showing
F0 acts independently of every component.

**E2. F2 and capacity.** F2 is implied by C2 when the largest expert capacity does not exceed the F2 cap of every group present, since a group's count for an expert cannot exceed that expert's total; this holds in
{{f2_implied}} of {{f2_batches}} paired batches (balanced capacity, age grouping). In the exception the saved assignments satisfy F2 ({{f2_viol}} violations), but satisfaction is not redundancy and we do not argue F2 has no
effect on the optimum there. The total human budget per 1000-alert batch is {{budget_1000}} cases ({{budget_pct}}%, from the saved capacities), which is generous; DeCCaF's mean realised deferral rate ranges from
{{defrate_deccaf_min}}% to {{defrate_deccaf_max}}% across regimes. Individual expert caps still bind: in {{cap_any}}% of batches at least one expert reaches capacity (median total utilisation {{cap_util_med}}; by regime
{{cap_util_reg_min}} to {{cap_util_reg_max}} for DeCCaF; post hoc diagnostics).

**E3. Solver behaviour.** Of {{solves_total}} routing solves (300 s limit, one worker, scale 10000), {{solves_OPTIMAL}} are OPTIMAL, {{solves_FEASIBLE}} FEASIBLE, {{solves_UNKNOWN}} UNKNOWN without an incumbent and {{solves_INFEASIBLE}} infeasible
(recomputed from saved logs; matches the manuscript). UNKNOWN solves occur only in ablation variants ({{unknown_methods}}); the number for DeCCaF, F1-only or Full is {{unknown_focal}}. {{n_atlimit}} solves ({{pct_atlimit}}%) reach the limit.
For DeCCaF, F1-only and Full (n = {{n_deccaf}} solves each) {{nonopt_deccaf}}, {{nonopt_c}} and {{nonopt_e}} are not proven optimal, with median times {{rt_med_deccaf}} s, {{rt_med_c}} s and {{rt_med_e}} s (90th percentile {{rt_p90_deccaf}}, {{rt_p90_c}}, {{rt_p90_e}} s;
longest Full solve {{e_rt_max}} s). The same DeCCaF configuration had median {{rt_med_deccaf_abl}} s in the ablation run, so cross-run timings are indicative only. Among FEASIBLE incumbents the median gap is {{feas_gap_med}},
the 90th percentile {{feas_gap_p90}} and the maximum {{feas_gap_max}}. In the scalability grid {{scal_cells_all_opt}} of {{scal_cells}} cells are fully OPTIMAL; at N = {{scal_small_n}} with {{n_experts_big}} experts all {{scal_50_50_nonopt}} solves are non-optimal (median {{scal_50_50_med}} s)
while at N = {{scal_large_n}} with {{n_experts_big}} experts {{scal_1000_50_nonopt}} are (median {{scal_1000_50_med}} s). Runtime is therefore not monotone in nominal size, and we make no complexity claim.

**E4. Expected versus realised EO (manuscript).** Over {{eo_strata}} FairDefer strata ({{eo_records}} eligible batch records of {{eo_all_eligible}} across methods) Pearson correlations between expected and realised EO range from {{eo_pear_min}} to {{eo_pear_max}}
and Spearman from {{eo_spear_min}} to {{eo_spear_max}}. Weak batch-level association does not contradict lower mean realised EO, but the expected-EO quantity is not an assurance estimator.
*Tolerance:* the .02 setting has a lower mean EO difference from DeCCaF than the .05 setting in {{eps02_lower_n}} of 6 regimes (point estimates, printed in the manuscript table); settings stricter than .02 were not run.

## Reviewer 8hAz

**W1 (novelty relative to DeCCaF).** [TEXT] We agree the contribution should be stated narrowly. Inherited from DeCCaF (as described in our related work): restricted-observation expert modelling, the cost-sensitive expected-cost objective,
unique assignment, hard per-expert capacities and global constraint-programming assignment per batch. In our experiments DeCCaF is the same routing code with every fairness constraint disabled.
Added: F0 (expected EO across groups, with an eligibility threshold and denominator floor), F1 (deferral parity), F2 (group-to-expert cap), optional F3, slack-softening, and an evaluation that separates ex ante from realised fairness.
We do not claim a new solver or learning-to-defer loss. In the revision we will list inherited versus added components explicitly.

**W2 (constraint explanation, expected-versus-realised EO, mechanisms).** [DONE-sealed / TEXT / OPEN] F0 acts on group differences in expected sensitivity, F1 on exposure to human review, F2 on concentration on a single expert, F3 (off in the main comparison) on expected cost
parity. The sealed evidence supports a partial mechanism: F1 accounts for deferral-rate parity, and F0 adds EO reduction in {{n_sig}} of 6 regimes beyond F1 (E1). The expected-EO proxy is a weak batch-level predictor of realised EO (E4).
We have not analysed *which* cases are rerouted by F0, so a case-level mechanism is **[OPEN]**. Finite-sample uncertainty of realised EO and calibration of the estimates feeding F0 are in the integration section below **[PENDING-T2]**.
In the revision we will expand the per-constraint description and the expected-versus-realised discussion in the main text.

**W3 (comparison with existing or adapted fairness-aware allocation methods).** [OPEN] No external fairness-aware allocation method has been evaluated. The closest method (Keswani et al.) is formulated without the hard individual capacities and restricted expert observations
that our setting additionally imposes, and we did not adapt it post hoc. Within our framework the comparators are DeCCaF, F1-only and the sealed ablation variants. F1-only is a constrained version of our own allocator, not an independent baseline.
An adaptation protocol for an external method is future work and is not promised here.

**W4 (F0-only, F1-only, F0+F1 and full ablations).** [DONE-post hoc / OPEN] We agree the original ablation disabled F0 in every variant. Using sealed runs we now have DeCCaF, **F1-only** and **Full** (E1, Tables R1-R2). **F0-only and F0+F1 have not been run**:
they require the frozen test-input bundles, which are not available in any local checkout, and are reported as unresolved. The F1+F2 arm was likewise not run; because F2 is implied by capacity in nearly all paired batches (E2), F1-only and F1+F2 share a feasible set there.

**W5 (fairness-utility trade-off).** [DONE-sealed / DONE-post hoc / OPEN] Two EO tolerances (.02, .05) were evaluated; the .02 setting has the lower mean EO difference from DeCCaF in {{eps02_lower_n}} of 6 regimes (E4). Relative to DeCCaF, Full changes realised cost by {{ea_cost_min}} to {{ea_cost_max}} per 100 alerts,
and relative to F1-only by {{ec_cost_min}} to {{ec_cost_max}} (E1). A fuller frontier was planned ({{pareto_evals}} trial-policy evaluations in the frozen configuration) but excluded before any Pareto outcome was observed because it was computationally infeasible within the submission deadline;
no reduced grid was run. A trade-off frontier is therefore **[OPEN]**, and the two operating points are not a Pareto frontier.

**W6 (solver scalability and the 300 s limit).** [DONE-sealed / OPEN] See E3. {{n_atlimit}} of {{solves_total}} solves ({{pct_atlimit}}%) reach the limit; a batch of 1000 alerts under Full takes a median of {{rt_med_e}} s and at most {{e_rt_max}} s, so a deployment would need to tolerate batch latency of up to five minutes or accept an incumbent.
Incumbent quality varies (median gap {{feas_gap_med}}, 90th percentile {{feas_gap_p90}}), which is why we report OPTIMAL-only sensitivity. Sensitivity to other time limits and a deployment latency analysis were not run **[OPEN]**.

**W7 (formulations, experimental details and solver diagnostics mainly in the supplement).** [TEXT] We agree. In the revision we will move the core formulation, experimental protocol and a compact solver-status/runtime summary into the main text as space permits.

## Reviewer 6397

- **Incremental novelty.** [TEXT] See 8hAz W1.
- **No independent fairness-aware baseline.** [OPEN] See 8hAz W3. We do not present F1-only as an independent state-of-the-art baseline.
- **Finite-sample EO uncertainty.** [PENDING-T2] The submission's intervals are over 25 trials and do not quantify sampling uncertainty of realised EO from finite group positives; see the integration section.
- **Missing F0 ablation.** [DONE-post hoc / OPEN] See 8hAz W4 and E1: F1-only versus Full is available; F0-only and F0+F1 are not.
- **Simulated-expert misspecification.** [OPEN] The router uses learned error models fitted to restricted observations from the simulator's own family, so misspecified simulators were not tested and no result is claimed. Calibration evidence is in the integration section **[PENDING-T2]**.
- **Generous total human capacity.** [OPEN] We agree: the total budget is {{budget_pct}}% of alerts and DeCCaF's deferral rate reaches {{defrate_deccaf_max}}% in some regimes (E2). Per-expert caps still bind. A skewed-capacity comparison exists in the manuscript, but tighter total budgets were not evaluated and no result is claimed.
- **F2 inactivity.** [DONE-post hoc] Confirmed: F2 is implied by capacity in {{f2_implied}} of {{f2_batches}} paired batches (E2). We will state that F2 does not contribute under balanced, generous capacity and that regimes where it binds are untested **[OPEN]**.
- **Missing absolute fairness measures.** [DONE-sealed / TEXT] Absolute realised gaps are in Table R1: EO gap {{abs_eo_deccaf_min}} to {{abs_eo_deccaf_max}} for DeCCaF and {{abs_eo_full_min}} to {{abs_eo_full_max}} for Full across regimes, with deferral gaps and intervals in `reviewer_evidence_table.csv`. We will add absolute levels to the main text.
- **Nonmonotonic CP-SAT runtime.** [DONE-sealed] Acknowledged and reported; see E3 and 8hAz W6. We offer no causal explanation.
- **Presentation and reproducibility.** [TEXT] See d4vh. The root seed (20260924), configuration, package versions and solver statuses are retained with the artifacts; we will summarise these in the main text.

## Reviewer d4vh

- **Methodological novelty.** [TEXT] See 8hAz W1.
- **Why CP-SAT rather than an MIP/LP solver.** [TEXT] With only unique-assignment and capacity constraints the problem is a transportation problem, for which an LP relaxation is integral. F0, F1 and F2 add group-level aggregate constraints that couple decisions across cases
  (F0 compares group-level expected true-positive sums, F1 ties each group's deferral count to the batch total, F2 bounds group-by-expert counts competing for the same capacity), so integrality is no longer guaranteed in general and a fractional assignment cannot be executed.
  The model is therefore a 0-1 linear program with integer-scaled coefficients. CP-SAT is a practical choice: native 0-1 modelling, warm-start hints, open source, and per-solve status/bound/gap reporting. We did **not** benchmark MIP solvers and make no claim that CP-SAT is faster or better; the same model could be given to any MIP solver **[OPEN]**.
- **Unclear problem formulation.** [TEXT] We will add a compact formulation (variables, C1-C2, F0-F3, objective) and state which constraints are active in each experiment.
- **Undefined abbreviations (BAF, OE).** [TEXT] The source does not expand BAF (Bank Account Fraud) and uses several short names (EO, OC, FR, OvA). We will define every abbreviation at first use.
- **Unreadable Figure 1.** [TEXT] We will redraw the expected-versus-realised EO figure with larger panels and fonts.
- **Overall presentation.** [TEXT] See 8hAz W7.

## Reviewer Ln1K

- **Expert-simulation realism.** [OPEN] Experts are simulated: feature-dependent error probabilities with independently drawn per-expert parameters. No observed human decisions are used, and we do not claim realism beyond controlled heterogeneity.
- **Stricter fairness tolerances.** [OPEN] Only .02 and .05 were evaluated (E4); recorded slack in the F1-only and Full trials has maximum {{slack_max}}, so no setting requiring slack was explored. Results for tolerances stricter than .02 are not available.
- **Operational batch scheduling.** [OPEN] Batches of 1000 are formed by a seeded random permutation of the alerted month-7 cases, with capacities regenerated per batch. Arrival-order scheduling and batch-size effects on fairness were not studied; batch size was varied only for runtime (E3).
- **Expert-error correlation.** [OPEN] Simulated errors are conditionally independent across experts given case features and the label (separate random draws per expert); correlation arises only through shared features and labels. Common-mode error scenarios were not evaluated.
- **Changes in expert performance over time.** [OPEN] Expert parameters are fixed across the test month; no drift is modelled. The temporal split tests upstream-model shift only.

## Terminal 2 integration (PLACEHOLDER; do not cite until filled)

<!-- T2-INTEGRATION-START -->
**Status: pending. No bootstrap or calibration number appears in this draft.**

- **T2-A. Bootstrap / finite-sample uncertainty of realised EO** (6397 finite-sample EO; 8hAz W2). Insert: method, resampling unit, replicates, regimes and policies covered, intervals, and the saved CSV they come from.
- **T2-B. Calibration results** (6397 misspecification; 8hAz W2; Ln1K realism). Insert: which models are calibrated (risk model, expert-error models), metrics, regimes, saved CSV, and a statement of what the result does and does not say about simulator misspecification.
- Before integration: verify each number against Terminal 2's saved CSVs, add registry entries in `scripts/rebuttal_reviewer_response.py`, and re-run `evidence_verification.md`.
<!-- T2-INTEGRATION-END -->

## Completed analyses versus unresolved concerns

| Concern | Status | Basis |
|---|---|---|
| Novelty relative to DeCCaF (8hAz W1; 6397; d4vh) | Clarified; text revision planned | Related work and code path |
| Constraint explanation, expected-vs-realised EO (W2) | Partly done | E1, E4; case-level mechanism open; T2 pending |
| External or adapted fairness-aware baseline (W3; 6397) | **Unresolved** | None evaluated |
| F1-only vs Full ablation (W4; 6397) | Done post hoc, with caveats | E1, Tables R1-R2 |
| F0-only, F0+F1, F1+F2 arms (W4) | **Unresolved** | Frozen bundles unavailable |
| Fairness-utility frontier (W5) | **Unresolved**; two operating points only | Pareto sweep excluded for compute |
| Solver scalability and the time limit (W6; 6397) | Reported, not extended | E3 |
| Presentation, formulation, abbreviations, Figure 1 (W7; 6397; d4vh) | Text revision planned | None needed |
| F2 inactivity (6397) | Confirmed | E2 |
| Generous total capacity (6397) | Acknowledged; **unresolved** | E2 |
| Absolute fairness measures (6397) | Available; text revision planned | Table R1 |
| MIP/LP choice (d4vh) | Rationale given; no benchmark | Formulation argument |
| Finite-sample EO uncertainty, misspecification (6397) | **Pending Terminal 2** | Placeholder |
| Tighter tolerances, batch scheduling, error correlation, drift, realism (Ln1K) | **Unresolved** | Limitations |

## Appendix tables

**Table R1. Realised group gaps and cost, original 25-trial results** (mean EO gap / deferral gap / cost per 100 alerts per policy; last columns: paired Full minus F1-only difference with Student-t 95% interval).

{{TABLE_MAIN}}

**Table R2. Full minus F1-only EO difference: original denominators and post hoc sensitivity.**

{{TABLE_SENS}}
