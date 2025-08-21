# Submission evidence and editorial review

Reviewed 2026-10-04 UTC. This is a post-experiment evidence review, not a new
analysis plan, significance test or permission to modify experimental settings.

## Scientific review

The original manuscript's complete experimental sections, abstract/conclusion,
feasibility assurances and F0 reliability language were inspected. Original
cells and numeric tokens remain in `audit/submission_manuscript_before.tex` and
`audit/submission_original_numeric_inventory.csv`. The submission claim audit
contains explicit statuses, source artifacts and required revisions. Ambiguous
original secondary-table operating conditions were not inferred from proximity
to generated values.

Key decisions for the evidence-linked replacement:

- Main cost is realised cost per 100 **alerts**, not an expected solver cost.
  DeCCaF has the lowest point mean in four, not all six regimes. A lower held-out
  cost under fairness is possible without contradicting expected-cost optimisation.
- Both frozen FairDefer settings and all six regimes are retained. EO and
  deferral differences are separated from cost disparity and concentration.
  Consultation concentration is higher than the implemented OvA baseline in
  every main regime for both FairDefer settings.
- Expected/realised EO correlations are reported by the existing strata only.
  The original “closely tracks” assertion is contradicted, not rescued by mean
  EO improvements. No correlation CI, pooling or extra filtering is added.
- All five ablation failures remain unavailable in the original denominator.
  One affected condition has n=23, three have n=24; others have n=25. UNKNOWN
  without incumbent is distinct from INFEASIBLE. Incomplete estimates cannot
  be described as complete paired comparisons.
- Ablation All includes Def/Cost/Conc but not EO. The F2 all-group-cases
  denominator and the human-consultation concentration metric are distinct.
  This prevents interpreting nonbinding caps as a guarantee of lower measured
  consultation concentration.
- Group and capacity results retain mixed effects. Dedicated scalability ran
  in full after the outcome-independent deadline rule passed. Nonmonotonic
  runtimes and large small-batch/large-team gaps are preserved without a
  speculative causal explanation.
- No feasible constrained batch uses positive recorded slack. Continuous EO
  rounding exceedances still occur and are not described as exact satisfaction.
- Available calibration metrics are reported without fabricating overall
  whole-test ECE. Labels were parsed for validity, not literally inaccessible;
  audited fitting/selection excluded month 7.

The full Pareto class is omitted under the timestamped deadline amendment,
not classified as a scientific failure. The original full study is not complete.

## Bibliography/packaging audit: unresolved

No bibliography, IJCAI style or named.bst was supplied. A TeX installation attempt
failed because sudo requires an interactive password. No password was requested
or bypassed, and no scientific outputs were changed to accommodate compilation.
The target venue/track/page limit and exact submission deadline are unconfirmed.

Primary-source checks identified the following reference issues. These do not
change experimental evidence, but must be resolved before submission:

| Existing key/context | Primary-source evidence | Required action |
|---|---|---|
| `pfrommer2024workload` | [Cost-Sensitive Learning to Defer to Multiple Experts with Workload Constraints](https://arxiv.org/abs/2403.06906) is by Jean V. Alves and coauthors and introduces DeCCaF. | Correct author attribution/BibTeX; do not invent a Pfrommer paper. |
| `zhao2025noneed` | [No Need for Learning to Defer?](https://arxiv.org/abs/2509.12573) is by Tim Bary, Benoît Macq and Louis Petit. | Resolve intended source and author-year metadata. |
| `verma2023defermulti` | [Verma, Barrejon and Nalisnick, AISTATS 2023](https://proceedings.mlr.press/v206/verma23a.html) trains multi-expert surrogate losses. | Clarify that this repository's frozen OvA is an operational greedy expected-cost comparator, not a reproduction of that training algorithm. |
| `alves2025benchmark` | The authors' [FiFAR repository](https://github.com/feedzai/fifar-dataset/blob/main/README.md) points to an upgraded Scientific Data version. | Verify the intended upgraded article's complete metadata before adding BibTeX. |
| `uncertaintyaware2024collab` | [Author publication page](https://research.feedzai.com/publication/uncertainty-aware-systems-for-human-ai-collaboration/) lists Vasco Pearson and coauthors and a TMLR publication; a 2024 thesis also exists. | Disambiguate article vs thesis and publication year. |
| `keswani2022closed` | Candidate is Designing Closed Human-in-the-loop Deferral Pipelines, arXiv:2202.04718; the 2023 closed-loop task allocation article is different. | Verify the intended version rather than substituting a similarly titled article. |

Verified contextual sources include the [BAF dataset paper](https://proceedings.neurips.cc/paper_files/paper/2022/hash/d9696563856bd350e4e7ac5e5812f23c-Abstract-Datasets_and_Benchmarks.html),
[Leitão et al. 2022](https://arxiv.org/abs/2206.13202), and
[Narasimhan et al. 2022](https://proceedings.neurips.cc/paper_files/paper/2022/hash/bc8f76d9caadd48f77025b1c889d2e2d-Abstract-Conference.html).
This is not a complete bibliography certificate. Missing/unverified citations
remain an explicit submission risk; a source-only empirical reconciliation is
not declared a compiled, venue-compliant submission.
