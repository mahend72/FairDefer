# Draft response to the AAMAS 2027 reviewers (rebuttal deadline 24 November 2026)

> **Drafting notes (delete before submission).** (1) The review texts are not in the repository. Responses are organised by the concerns
> named in the brief (novelty, F0 attribution, fairness-aware baselines, F2 redundancy, capacity, solver behaviour, CP-SAT and presentation);
> W1-W7 of 8hAz must be matched to these themes by hand (see the mapping table in Part B). (2) Every number below is inserted from
> saved CSVs by `scripts/rebuttal_reviewer_response.py` and checked in `evidence_verification.md`. (3) The new analyses (E-C contrasts,
> single-trial exclusion, OPTIMAL-only sensitivity, F2 audit, runtime summaries) are post hoc re-analyses of the sealed run; no new solver
> experiment was run and the manuscript has not been changed. (4) Sentences beginning "In the revision we will" are text-only edits.
> Trim to the venue's length limit.

## Part A. Shared responses

### A1. Novelty and relation to DeCCaF

We agree the contribution should be stated precisely. Following the related-work description of DeCCaF (Alves et al.), the following are
**inherited**: restricted-observation expert-error modelling, the cost-sensitive expected-cost objective, unique assignment (C1),
hard per-expert capacities (C2), and global constraint-programming assignment per batch. In our experiments the DeCCaF baseline is the same
routing code with every fairness constraint disabled, so any difference to FairDefer is attributable to the constraints below.

FairDefer **adds**: (i) F0, an expected equal-opportunity constraint across groups (with an eligibility mass threshold and a denominator
floor); (ii) F1, group deferral-rate parity to the batch average; (iii) F2, a group-to-expert assignment cap; (iv) optional F3
(expected-cost parity, off in the main comparison); (v) slack-softening with explicit penalties; and (vi) an evaluation that separates the
ex ante fairness quantity used by the allocator from fairness realised after outcomes are known, including a test of whether expected EO
predicts realised EO. We do not claim a new solver, a new deferral loss, or a modelling advance in human behaviour; the contribution is the
fairness-constrained allocation formulation and its evaluation.

### A2. Why the constraints couple decisions, and why a binary formulation

With only C1 and C2, assigning unit cases to capacity-limited workers is a transportation problem with a network (totally unimodular)
structure. F0, F1 and F2 are aggregate constraints over groups: F0 compares group-level expected true-positive sums that involve every case
in two groups; F1 ties each group's deferral count to the batch total; F2 bounds group-by-expert counts that compete with C2 for the same
capacity. These side constraints link decisions across cases, so integrality of an LP relaxation is no longer guaranteed in general, and
a fractional assignment cannot be executed (a case goes to one worker), while rounding can violate capacities or group tolerances. A 0-1
linear formulation with integer-scaled coefficients represents the problem directly. Independent pointwise decisions cannot jointly enforce shared capacities and group constraints, as noted in the manuscript. Global allocation also matters
empirically: in the sealed runs the fairness-unconstrained global allocator (DeCCaF) has lower mean realised cost than pointwise
OvA-Greedy in all six regimes, with a paired 95% interval excluding zero in 5 of 6 (mean differences -1.174 to -0.004 per 100 alerts; post hoc).

### A3. Why CP-SAT, without a solver claim

CP-SAT is an implementation choice: it models 0-1 linear constraints natively, accepts a warm-start hint (we pass a pointwise solution), is
open source, and reports status, bound and gap for each solve, which lets us audit solver behaviour. We did **not** benchmark mixed-integer
solvers and make no claim that CP-SAT is faster or better than them; the formulation is a 0-1 linear program and could be handed to any
such solver. In the revision we will state this explicitly.

### A4. Does F0 contribute beyond F1? (F0 attribution)

We agree the original ablation could not answer this: it disabled F0 in every variant. We therefore re-analysed the sealed paired trials.
**F1-only** is the sealed ablation `Only Def` (deferral parity .02); **Full** is the sealed `FairDefer-0.02` (F0 = F1 = .02, F2 = .7);
DeCCaF is unconstrained. All three use the same frozen month-7 predictions, expert decisions, batches, capacities and seeds. Means below are
over 25 paired trials (EO = realised absolute TPR gap, def = realised deferral-rate gap, cost per 100 alerts); the last columns give the
paired Full minus F1-only difference with a Student-t 95% interval.

| ar | lambda | DeCCaF EO / def / cost | F1-only EO / def / cost | Full EO / def / cost | n | Full - F1-only EO diff [95% CI] | Full - F1-only cost diff [95% CI] | class |
|---|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | 0.0078 / 0.0689 / 0.950 | 0.0078 / 0.0233 / 0.941 | 0.0078 / 0.0230 / 0.941 | 25/25 | 0.0000 [-0.0009, 0.0009] | 0.000 [-0.007, 0.007] | inconclusive |
| 0.05 | 0.057 | 0.0380 / 0.0577 / 2.941 | 0.0343 / 0.0248 / 2.939 | 0.0310 / 0.0240 / 2.963 | 25/25 | -0.0033 [-0.0067, 0.0002] | 0.024 [-0.015, 0.063] | inconclusive |
| 0.05 | 0.285 | 0.0614 / 0.0401 / 5.469 | 0.0557 / 0.0199 / 5.461 | 0.0397 / 0.0184 / 5.499 | 25/25 | -0.0160 [-0.0252, -0.0069] | 0.038 [0.005, 0.071] | CI excludes 0 |
| 0.15 | 0.0114 | 0.0233 / 0.0928 / 0.751 | 0.0189 / 0.0234 / 0.745 | 0.0178 / 0.0238 / 0.745 | 25/25 | -0.0011 [-0.0019, -0.0003] | 0.001 [-0.003, 0.004] | CI excludes 0 |
| 0.15 | 0.057 | 0.0402 / 0.0306 / 1.601 | 0.0409 / 0.0185 / 1.610 | 0.0269 / 0.0186 / 1.621 | 25/25 | -0.0140 [-0.0200, -0.0080] | 0.011 [-0.005, 0.027] | CI excludes 0 |
| 0.15 | 0.285 | 0.0763 / 0.0781 / 2.612 | 0.0635 / 0.0219 / 2.615 | 0.0346 / 0.0166 / 2.632 | 25/25 | -0.0288 [-0.0389, -0.0188] | 0.017 [-0.004, 0.037] | CI excludes 0 |

**What the evidence supports.** The Full-versus-F1-only EO difference has a 95% interval excluding zero in 4 of 6 regimes
(`ar=0.05, lambda=0.285`; `ar=0.15, lambda=0.0114`; `ar=0.15, lambda=0.057`; `ar=0.15, lambda=0.285`), with reductions of 0.0011 to
0.0288 in absolute terms (5.7% to 45.4% of the F1-only gap). The remaining 2 regimes are
inconclusive (`ar=0.05, lambda=0.0114`: 0.0000 [-0.0009, 0.0009]; `ar=0.05, lambda=0.057`: -0.0033 [-0.0067, 0.0002]). The effect is practically small
at `ar=0.15, lambda=0.0114` (-0.0011 [-0.0019, -0.0003]). Relative to DeCCaF, F1-only already lowers EO with an interval excluding zero in 4 of 6 regimes, so F1 is not irrelevant for EO;
but in the regimes with the largest Full-versus-F1-only effects it accounts for roughly 26% (`ar=0.05, lambda=0.285`) and 31% (`ar=0.15, lambda=0.285`) of the
Full-versus-DeCCaF EO reduction, and for none at `ar=0.15, lambda=0.057` (0.0007 [-0.0014, 0.0028]). These shares are ratios of means without an interval and are descriptive. F1 is mainly responsible for deferral disparity: F1-only versus DeCCaF has an interval excluding zero in
6 of 6 regimes, whereas Full versus F1-only does so in 1 (largest absolute difference 0.0054).

**Post hoc sensitivity (retained alongside the original 25-trial results).** F2 is implied by expert capacity in 1309 of
1310 paired batches (A5); the one exception lies in trial 14 of `ar=0.05, lambda=0.285`. Excluding that trial gives n = 24 and -0.0162 [-0.0257, -0.0066].
Restricting to trials in which every batch of both policies solved to proven optimality (n between 20 and 25 of 25 per regime) leaves the interval excluding zero in
4 of 6 regimes (e.g. `ar=0.05, lambda=0.285`: n = 21, -0.0101 [-0.0163, -0.0039]).

| ar | lambda | original (all pairs) EO Full - F1-only | n | post hoc: excl. trial 14 where F2 not implied | n | post hoc: OPTIMAL-only trials | n |
|---|---|---|---|---|---|---|---|
| 0.05 | 0.0114 | 0.0000 [-0.0009, 0.0009] | 25 | not needed (F2 implied in all batches) | - | 0.0000 [-0.0009, 0.0009] | 25 |
| 0.05 | 0.057 | -0.0033 [-0.0067, 0.0002] | 25 | not needed (F2 implied in all batches) | - | -0.0031 [-0.0067, 0.0004] | 23 |
| 0.05 | 0.285 | -0.0160 [-0.0252, -0.0069] | 25 | -0.0162 [-0.0257, -0.0066] | 24 | -0.0101 [-0.0163, -0.0039] (also excl. trial 14) | 21 |
| 0.15 | 0.0114 | -0.0011 [-0.0019, -0.0003] | 25 | not needed (F2 implied in all batches) | - | -0.0011 [-0.0019, -0.0003] | 25 |
| 0.15 | 0.057 | -0.0140 [-0.0200, -0.0080] | 25 | not needed (F2 implied in all batches) | - | -0.0143 [-0.0206, -0.0081] | 24 |
| 0.15 | 0.285 | -0.0288 [-0.0389, -0.0188] | 25 | not needed (F2 implied in all batches) | - | -0.0266 [-0.0380, -0.0152] | 20 |

**Caveats.** The Full-versus-F1-only contrast was assembled from two sealed experiments that share bundles and seeds; it was not pre-specified,
no multiplicity adjustment is applied across regimes and metrics, and intervals describe variation over 25 trials on one test month with
simulated experts. F0 here is the soft constraint with slack penalty. We do not claim that F0 acts independently of every other component,
only that, with F2 redundant by capacity, the sealed contrast isolates F0's increment over F1 up to solver tie-breaking.

### A5. F2 and capacity

F2 is implied by C2 whenever the largest expert capacity does not exceed the F2 cap of every group present, because a group's count for an
expert cannot exceed that expert's total. We checked this from saved capacities and group counts: it holds in 1309 of 1310
paired batches. The exception is a 4-case final batch in which the smaller group has one case (F2 cap 0, expert capacity 1). In that batch
the saved assignments satisfy F2 (0 violations), but we treat satisfaction as distinct from redundancy and do not argue that F2
has no effect on the optimum there. The audit covers the balanced-capacity, age-grouping main configuration; F2 was therefore not exercised
in a regime where it binds, and we make no claim about its effect in such regimes.

Capacity itself is a binding resource in the experiments: in 99.8% of batches at least one expert reaches capacity (median total
utilisation 0.82, on average 71% of experts at capacity; by regime the median total utilisation of DeCCaF ranges from
0.21 to 0.98; post hoc diagnostics from saved assignments). Capacities are synthetic (balanced or skewed
allocations of a fixed review budget), not measured workloads.

### A6. Solver behaviour

Over 22,770 routing solves (300 s limit, one worker, scale 10000) 22,570 are OPTIMAL, 186 return a FEASIBLE
incumbent, 14 end UNKNOWN without an incumbent and 0 are infeasible; these counts were recomputed from the saved batch logs
and match the manuscript. The 14 UNKNOWN solves occur only in ablation variants (All, Only Cost); the number for DeCCaF, F1-only or Full is 0. For those three policies (n = 1,310 solves each), 5, 4 and 12 solves respectively are not proven optimal;
median solve times are 10.5 s, 41.8 s and 64.0 s (90th percentile 21.8, 67.4, 99.8 s). Constraints therefore
lengthen solves, and the same DeCCaF configuration had median 17.6 s in the ablation run, so cross-run timings are indicative only.
Among FEASIBLE incumbents the median optimality gap is 0.0039 but the 90th percentile is 0.4095 (maximum 0.565); proven-optimal solves
have a maximum recorded gap of 0 (as expected for a proven optimum). We therefore restrict claims to the sensitivity analyses above rather than asserting near-optimality. Runtime is non-monotonic in nominal problem size in the scalability grid
(459 of 500 solves OPTIMAL), and we do not claim a complexity curve.

### A7. Presentation

In the revision we will (text only): add a notation table; state for each experiment which of F0-F3 are enabled, including that the ablation disabled F0;
separate inherited from added components as in A1; and state the CP-SAT rationale in A3 without solver claims.

## Part B. Reviewer-specific responses

### Reviewer 8hAz (W1-W7)

The individual weaknesses are not available in the repository; the table maps the themes to responses. Replace the first column with the actual W-numbers.

| Review item | Theme | Response | Status |
|---|---|---|---|
| W? | Is the gain due to F0 or to F1/F2? | A4, A5: Full vs F1-only EO interval excludes zero in some regimes; F2 implied by capacity in nearly all batches | Answered by existing sealed evidence (post hoc, not pre-specified) |
| W? | Fairness-aware baseline | A4: F1-only is a within-framework comparator, not an external method; no direct F1+F2 arm | Partly answered; direct F1+F2 and external baseline remain future work |
| W? | Capacity constraints | A5: capacity binds; capacities synthetic | Answered descriptively; real workloads future work |
| W? | Solver status, gaps, runtime | A6 | Answered by saved logs; no MIP comparison |
| W? | Novelty / contribution | A1 | Clarified; no new claim |
| W? | Realised vs expected EO | Manuscript Sec. on expected-EO reliability: expected EO is not a reliable batch-level predictor | Already in submission |
| W? | Simulated experts, single dataset | Stated limitation | Future work, requires new data |

### Reviewer 6397

*Novelty and fairness-aware baselines.* See A1 and A4. We do not present F1-only as an independent state-of-the-art baseline; it is the same allocator with deferral parity only.
The related fair multi-expert method (Keswani et al.) was not adapted because it is formulated without the hard individual capacities and restricted expert observations that our setting additionally imposes, as stated in the related-work section; this is a limitation, not a claim of superiority.

*F0 attribution and F2 redundancy.* See A4 and A5. With F2 implied in 1309 of 1310 paired batches, the sealed Full versus F1-only contrast isolates F0's increment up to solver tie-breaking; an F1+F2 arm was not run.

*Capacity limitations and solver behaviour.* See A5 and A6. Relative to F1-only, the Full policy's paired realised-cost difference has non-negative point estimates, +0.000 to +0.038 per 100 alerts across regimes
(at most 0.81% of F1-only cost); the interval excludes zero in 1 of 6 regimes (ar=0.05, lambda=0.285: 0.038 [0.005, 0.071]) and in 0 under the OPTIMAL-only restriction.
We therefore do not claim F0 is cost-free, and do not claim a cost penalty is established.

### Reviewer d4vh

*Novelty.* See A1: the contribution is the allocation formulation and evaluation, not a solver.
*CP-SAT justification.* See A2 and A3: the problem is a 0-1 linear program with aggregate side constraints; CP-SAT is a practical choice and no advantage over MIP solvers is claimed.
*Formulation and presentation.* See A7. Relative to DeCCaF, the full policy changes mean realised cost per 100 alerts by -0.0084 to +0.0301 (as printed in the manuscript), and reduces the realised deferral-rate gap with an interval excluding zero in 6 of 6 regimes and the realised EO gap in 5 of 6.

## Part C. Separation of answered concerns and future work

*Answered by existing evidence:* F0 increment over F1 (post hoc, with sensitivity); F2 structural redundancy under balanced capacity; solver statuses, gaps and runtimes;
capacity utilisation; contribution relative to DeCCaF. *Requires future experiments (not promised here):* direct F1+F2 arm; hard F0; MIP solver comparison;
fair multi-expert baseline under identical capacities; observed human experts; additional datasets or test periods; regimes where F2 binds. See `remaining_limitations.md`.
