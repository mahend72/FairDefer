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
seeds; 25 paired trials per regime. The Full-minus-F1-only realised EO difference has a 95% interval excluding zero in 4 of 6 regimes
(`ar=0.05, lambda=0.285`: -0.0160 [-0.0252, -0.0069]; `ar=0.15, lambda=0.0114`: -0.0011 [-0.0019, -0.0003]; `ar=0.15, lambda=0.057`: -0.0140 [-0.0200, -0.0080];
`ar=0.15, lambda=0.285`: -0.0288 [-0.0389, -0.0188]), i.e. reductions of 0.0011 to 0.0288 (5.7% to 45.4% of the F1-only gap);
the smallest of these (`ar=0.15, lambda=0.0114`) is practically small. The other 2 regimes are inconclusive (`ar=0.05, lambda=0.0114`: 0.0000 [-0.0009, 0.0009];
`ar=0.05, lambda=0.057`: -0.0033 [-0.0067, 0.0002]). F1 is the main driver of deferral disparity (F1-only vs DeCCaF: interval excludes zero in 6 of 6 regimes;
Full vs F1-only: 1). For EO, F1-only versus DeCCaF excludes zero in 4 of 6 regimes, but accounts for only about 26% and 31% of the
Full-versus-DeCCaF reduction at `ar=0.05, lambda=0.285` and `ar=0.15, lambda=0.285` (ratios of means, descriptive). *Cost:* Full minus F1-only is +0.000 to +0.038 per 100 alerts
(at most 0.81% of F1-only cost); the interval excludes zero in 1 of 6 regimes (ar=0.05, lambda=0.285: 0.038 [0.005, 0.071]) and in 0 under OPTIMAL-only.
*Post hoc sensitivity:* F2 is implied by expert capacity in 1309 of 1310 paired batches; the exception is the 4-case final batch of trial 14 at `ar=0.05, lambda=0.285`.
Excluding that trial gives n = 24, -0.0162 [-0.0257, -0.0066]. Restricting to trials in which every batch of both policies is OPTIMAL (n from 20 to 25 of 25) leaves 4 of 6 regimes excluding zero
(e.g. `ar=0.05, lambda=0.285`: n = 21, -0.0101 [-0.0163, -0.0039]).
*Caveats:* the contrast pairs two sealed experiments and was not pre-specified; there is no multiplicity adjustment; intervals describe variation over 25 trials on one test month with
simulated experts; F0 is the soft constraint with slack penalty; with F2 redundant by capacity the contrast isolates F0's increment over F1 up to solver tie-breaking, which is not the same as showing
F0 acts independently of every component.

**E2. F2 and capacity.** F2 is implied by C2 when the largest expert capacity does not exceed the F2 cap of every group present, since a group's count for an expert cannot exceed that expert's total; this holds in
1309 of 1310 paired batches (balanced capacity, age grouping). In the exception the saved assignments satisfy F2 (0 violations), but satisfaction is not redundancy and we do not argue F2 has no
effect on the optimum there. The total human budget per 1000-alert batch is 961 cases (96.1%, from the saved capacities), which is generous; DeCCaF's mean realised deferral rate ranges from
22.3% to 94.0% across regimes. Individual expert caps still bind: in 99.8% of batches at least one expert reaches capacity (median total utilisation 0.82; by regime
0.21 to 0.98 for DeCCaF; post hoc diagnostics).

**E3. Solver behaviour.** Of 22,770 routing solves (300 s limit, one worker, scale 10000), 22,570 are OPTIMAL, 186 FEASIBLE, 14 UNKNOWN without an incumbent and 0 infeasible
(recomputed from saved logs; matches the manuscript). UNKNOWN solves occur only in ablation variants (All, Only Cost); the number for DeCCaF, F1-only or Full is 0. 199 solves (0.87%) reach the limit.
For DeCCaF, F1-only and Full (n = 1,310 solves each) 5, 4 and 12 are not proven optimal, with median times 10.5 s, 41.8 s and 64.0 s (90th percentile 21.8, 67.4, 99.8 s;
longest Full solve 300.1 s). The same DeCCaF configuration had median 17.6 s in the ablation run, so cross-run timings are indicative only. Among FEASIBLE incumbents the median gap is 0.0039,
the 90th percentile 0.4095 and the maximum 0.565. In the scalability grid 17 of 20 cells are fully OPTIMAL; at N = 50 with 50 experts all 25 solves are non-optimal (median 300.0 s)
while at N = 1000 with 50 experts 0 are (median 123.448 s). Runtime is therefore not monotone in nominal size, and we make no complexity claim.

**E4. Expected versus realised EO (manuscript).** Over 12 FairDefer strata (2,554 eligible batch records of 10,216 across methods) Pearson correlations between expected and realised EO range from -0.1544 to 0.0908
and Spearman from -0.1892 to 0.1774. Weak batch-level association does not contradict lower mean realised EO, but the expected-EO quantity is not an assurance estimator.
*Tolerance:* the .02 setting has a lower mean EO difference from DeCCaF than the .05 setting in 6 of 6 regimes (point estimates, printed in the manuscript table); settings stricter than .02 were not run.

## Reviewer 8hAz

**W1 (novelty relative to DeCCaF).** [TEXT] We agree the contribution should be stated narrowly. Inherited from DeCCaF (as described in our related work): restricted-observation expert modelling, the cost-sensitive expected-cost objective,
unique assignment, hard per-expert capacities and global constraint-programming assignment per batch. In our experiments DeCCaF is the same routing code with every fairness constraint disabled.
Added: F0 (expected EO across groups, with an eligibility threshold and denominator floor), F1 (deferral parity), F2 (group-to-expert cap), optional F3, slack-softening, and an evaluation that separates ex ante from realised fairness.
We do not claim a new solver or learning-to-defer loss. In the revision we will list inherited versus added components explicitly.

**W2 (constraint explanation, expected-versus-realised EO, mechanisms).** [DONE-sealed / TEXT / OPEN] F0 acts on group differences in expected sensitivity, F1 on exposure to human review, F2 on concentration on a single expert, F3 (off in the main comparison) on expected cost
parity. The sealed evidence supports a partial mechanism: F1 accounts for deferral-rate parity, and F0 adds EO reduction in 4 of 6 regimes beyond F1 (E1). The expected-EO proxy is a weak batch-level predictor of realised EO (E4).
We have not analysed *which* cases are rerouted by F0, so a case-level mechanism is **[OPEN]**. Finite-sample uncertainty of realised EO and calibration of the estimates feeding F0 are in the integration section below **[PENDING-T2]**.
In the revision we will expand the per-constraint description and the expected-versus-realised discussion in the main text.

**W3 (comparison with existing or adapted fairness-aware allocation methods).** [OPEN] No external fairness-aware allocation method has been evaluated. The closest method (Keswani et al.) is formulated without the hard individual capacities and restricted expert observations
that our setting additionally imposes, and we did not adapt it post hoc. Within our framework the comparators are DeCCaF, F1-only and the sealed ablation variants. F1-only is a constrained version of our own allocator, not an independent baseline.
An adaptation protocol for an external method is future work and is not promised here.

**W4 (F0-only, F1-only, F0+F1 and full ablations).** [DONE-post hoc / OPEN] We agree the original ablation disabled F0 in every variant. Using sealed runs we now have DeCCaF, **F1-only** and **Full** (E1, Tables R1-R2). **F0-only and F0+F1 have not been run**:
they require the frozen test-input bundles, which are not available in any local checkout, and are reported as unresolved. The F1+F2 arm was likewise not run; because F2 is implied by capacity in nearly all paired batches (E2), F1-only and F1+F2 share a feasible set there.

**W5 (fairness-utility trade-off).** [DONE-sealed / DONE-post hoc / OPEN] Two EO tolerances (.02, .05) were evaluated; the .02 setting has the lower mean EO difference from DeCCaF in 6 of 6 regimes (E4). Relative to DeCCaF, Full changes realised cost by -0.0084 to +0.0301 per 100 alerts,
and relative to F1-only by +0.000 to +0.038 (E1). A fuller frontier was planned (9,750 trial-policy evaluations in the frozen configuration) but excluded before any Pareto outcome was observed because it was computationally infeasible within the submission deadline;
no reduced grid was run. A trade-off frontier is therefore **[OPEN]**, and the two operating points are not a Pareto frontier.

**W6 (solver scalability and the 300 s limit).** [DONE-sealed / OPEN] See E3. 199 of 22,770 solves (0.87%) reach the limit; a batch of 1000 alerts under Full takes a median of 64.0 s and at most 300.1 s, so a deployment would need to tolerate batch latency of up to five minutes or accept an incumbent.
Incumbent quality varies (median gap 0.0039, 90th percentile 0.4095), which is why we report OPTIMAL-only sensitivity. Sensitivity to other time limits and a deployment latency analysis were not run **[OPEN]**.

**W7 (formulations, experimental details and solver diagnostics mainly in the supplement).** [TEXT] We agree. In the revision we will move the core formulation, experimental protocol and a compact solver-status/runtime summary into the main text as space permits.

## Reviewer 6397

- **Incremental novelty.** [TEXT] See 8hAz W1.
- **No independent fairness-aware baseline.** [OPEN] See 8hAz W3. We do not present F1-only as an independent state-of-the-art baseline.
- **Finite-sample EO uncertainty.** [PENDING-T2] The submission's intervals are over 25 trials and do not quantify sampling uncertainty of realised EO from finite group positives; see the integration section.
- **Missing F0 ablation.** [DONE-post hoc / OPEN] See 8hAz W4 and E1: F1-only versus Full is available; F0-only and F0+F1 are not.
- **Simulated-expert misspecification.** [OPEN] The router uses learned error models fitted to restricted observations from the simulator's own family, so misspecified simulators were not tested and no result is claimed. Calibration evidence is in the integration section **[PENDING-T2]**.
- **Generous total human capacity.** [OPEN] We agree: the total budget is 96.1% of alerts and DeCCaF's deferral rate reaches 94.0% in some regimes (E2). Per-expert caps still bind. A skewed-capacity comparison exists in the manuscript, but tighter total budgets were not evaluated and no result is claimed.
- **F2 inactivity.** [DONE-post hoc] Confirmed: F2 is implied by capacity in 1309 of 1310 paired batches (E2). We will state that F2 does not contribute under balanced, generous capacity and that regimes where it binds are untested **[OPEN]**.
- **Missing absolute fairness measures.** [DONE-sealed / TEXT] Absolute realised gaps are in Table R1: EO gap 0.0078 to 0.0763 for DeCCaF and 0.0078 to 0.0397 for Full across regimes, with deferral gaps and intervals in `reviewer_evidence_table.csv`. We will add absolute levels to the main text.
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
- **Stricter fairness tolerances.** [OPEN] Only .02 and .05 were evaluated (E4); recorded slack in the F1-only and Full trials has maximum 0, so no setting requiring slack was explored. Results for tolerances stricter than .02 are not available.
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

| ar | lambda | DeCCaF EO / def / cost | F1-only EO / def / cost | Full EO / def / cost | n | Full - F1-only EO diff [95% CI] | Full - F1-only cost diff [95% CI] | class |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | 0.0078 / 0.0689 / 0.950 | 0.0078 / 0.0233 / 0.941 | 0.0078 / 0.0230 / 0.941 | 25/25 | 0.0000 [-0.0009, 0.0009] | 0.000 [-0.007, 0.007] | inconclusive |
| 0.05 | 0.057 | 0.0380 / 0.0577 / 2.941 | 0.0343 / 0.0248 / 2.939 | 0.0310 / 0.0240 / 2.963 | 25/25 | -0.0033 [-0.0067, 0.0002] | 0.024 [-0.015, 0.063] | inconclusive |
| 0.05 | 0.285 | 0.0614 / 0.0401 / 5.469 | 0.0557 / 0.0199 / 5.461 | 0.0397 / 0.0184 / 5.499 | 25/25 | -0.0160 [-0.0252, -0.0069] | 0.038 [0.005, 0.071] | CI excludes 0 |
| 0.15 | 0.0114 | 0.0233 / 0.0928 / 0.751 | 0.0189 / 0.0234 / 0.745 | 0.0178 / 0.0238 / 0.745 | 25/25 | -0.0011 [-0.0019, -0.0003] | 0.001 [-0.003, 0.004] | CI excludes 0 |
| 0.15 | 0.057 | 0.0402 / 0.0306 / 1.601 | 0.0409 / 0.0185 / 1.610 | 0.0269 / 0.0186 / 1.621 | 25/25 | -0.0140 [-0.0200, -0.0080] | 0.011 [-0.005, 0.027] | CI excludes 0 |
| 0.15 | 0.285 | 0.0763 / 0.0781 / 2.612 | 0.0635 / 0.0219 / 2.615 | 0.0346 / 0.0166 / 2.632 | 25/25 | -0.0288 [-0.0389, -0.0188] | 0.017 [-0.004, 0.037] | CI excludes 0 |

**Table R2. Full minus F1-only EO difference: original denominators and post hoc sensitivity.**

| ar | lambda | original (all pairs) EO Full - F1-only | n | post hoc: excl. trial 14 where F2 not implied | n | post hoc: OPTIMAL-only trials | n |
|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | 0.0000 [-0.0009, 0.0009] | 25 | not needed (F2 implied in all batches) | - | 0.0000 [-0.0009, 0.0009] | 25 |
| 0.05 | 0.057 | -0.0033 [-0.0067, 0.0002] | 25 | not needed (F2 implied in all batches) | - | -0.0031 [-0.0067, 0.0004] | 23 |
| 0.05 | 0.285 | -0.0160 [-0.0252, -0.0069] | 25 | -0.0162 [-0.0257, -0.0066] | 24 | -0.0101 [-0.0163, -0.0039] (also excl. trial 14) | 21 |
| 0.15 | 0.0114 | -0.0011 [-0.0019, -0.0003] | 25 | not needed (F2 implied in all batches) | - | -0.0011 [-0.0019, -0.0003] | 25 |
| 0.15 | 0.057 | -0.0140 [-0.0200, -0.0080] | 25 | not needed (F2 implied in all batches) | - | -0.0143 [-0.0206, -0.0081] | 24 |
| 0.15 | 0.285 | -0.0288 [-0.0389, -0.0188] | 25 | not needed (F2 implied in all batches) | - | -0.0266 [-0.0380, -0.0152] | 20 |
