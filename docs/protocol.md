# Operational definitions fixed before test experiments

## Temporal protocol and data

The author-approved correction in `configs/manuscript.yaml` is: months 0–3 for
upstream alert/risk training, 4–5 for downstream automated-worker/HEM training,
6 for validation, and 7 for final held-out evaluation. Public BAF Base v2 spans
exactly months 0–7. Both the data range and split are checked at runtime and in
regression tests. The upstream model is frozen before constructing downstream
alerts; its parameters and encoders are never fitted on months 4–5.

Before final evaluation, all 25 trials' upstream, automated, HEM and scalability
model variants are fitted without receiving the test partition. A global
`frozen.json` records their hashes and the complete preregistered grid. Test-label
access raises until that freeze exists. Every predeclared model scenario is scored
once on month 7; subsequent experiment/report stages reuse cached estimates and
outcomes. Completed routing evaluations are reused rather than rerun. Test results
never select configurations, seeds, thresholds, models or fairness parameters.

The dataset is acquired from the official Kaggle Base v2 endpoint. SHA256, row
count, available months, requested roles, and validation outcome are retained in
`data/processed/data_audit.json`. Case identifiers are original CSV row numbers.
No random train/test split or up/downsampling of the test population is used.

Preprocessing excludes `month` and `fraud_bool` from features. Numeric missing
values receive training medians; categorical levels come from the model's own
training months, with unseen levels represented as missing. BAF's negative-value
sentinels are retained as meaningful model inputs rather than imputed using test
data. No test labels are consulted by grouping, alert selection or routing.

## Models, threshold and calibration

Separate LightGBM models are fitted on the upstream-training (months 0–3) and
downstream-training (months 4–5) periods. Both use weights 1 for positives and lambda for negatives. The upstream
model's validation score quantile determines the alert threshold. The same fixed
threshold is applied to downstream training, validation and test. Ties/drift may
make achieved alert rate differ from nominal rate; achieved rate and realised
alert prevalence are reported, not forced to match the manuscript.

Specifically, for each trial and lambda, compute calibrated upstream scores on
the selection half of month 6. For requested `ar`, save
`tau = numpy.quantile(scores, 1-ar, method="higher")`. Alert a case iff its score
is `>= tau`, including ties. This is **not** top-k selection within month 7 or
within routing batches. Month-7 batches are formed only after the alerted set
is frozen by this rule. Consequently, thresholds, achieved alert rates, counts
and prevalence may vary by trial and lambda, not just nominal ar. The BAF
verification report retains every trial's values in `audit/test_alerts.csv`.
Its threshold replay uses month-6 feature scores only, with no fitting or test
threshold adjustment. Test prevalence is an evaluation output, never an input.

Validation month 6 is divided deterministically, without looking at labels,
into 50% hyperparameter/threshold selection and 50% calibration. Optuna TPE uses
weighted log loss on selection cases. Each fitted model records all candidate
parameters, selection losses, winning parameters, class weights and seed.
The default 20 trials search tree count 60–200 (step 20), leaves {7,15,31},
learning rate [0.025,0.15] log scale, minimum leaf size 20–100 (step 20),
and L2 penalty [0.01,10] log scale. Training is deterministic with two threads.

Cost-weighted raw scores q are corrected to posterior odds by
`p = q * w_negative / (w_positive*(1-q) + w_negative*q)`.
An unweighted sigmoid calibrator is fitted on the other validation half. A
single-class training stratum uses an explicitly recorded Jeffreys-smoothed
constant; a single-class calibration stratum uses odds correction only. These
fallbacks are reported rather than supplying invented positive examples.
Routing probabilities p_hat come from the months-0–3 upstream risk model.
The separate months-4–5 automated worker uses its own calibrated probabilities.
Automated decision threshold is lambda/(1+lambda), the Bayes threshold under
the specified cost ratio. Its conditional FN/FP probabilities are exactly
1-h(x) and h(x) because h(x) is deterministic given x.

## Synthetic expert environment

These are simulated error processes, not annotations from real reviewers and not
calibrated models of human cognition. Six features drive expertise: age, income,
credit risk, name/email similarity, application velocity and session length.
They are standardized using downstream-training means/standard deviations and
clipped to [-4,4]. Per expert, fixed Gaussian draws define:

* FN intercept: -1.1 + 0.65 Z;
* FP intercept: -2.3 + 0.65 Z;
* decision-threshold tendency: 0.4 Z, added to FN and subtracted from FP;
* independent FN/FP feature coefficients: 0.5 Z each.

The logistic link maps these additive scores to feature-dependent error rates.
Given ground truth, a keyed uniform draw determines whether that expert makes
an FN or FP. Ground truth is used only at the simulator/evaluation boundary;
the router receives learned error estimates, never simulator probabilities,
labels or realised expert decisions. SplitMix64 draws keyed by case ID and
expert make observations invariant to batching, row order and subset queries.

One uniformly selected worker o(j) supplies each training/validation observation
in the default restricted-label protocol. The records are saved with case ID,
worker ID, decision, label and month. HEM-FN trains on positive alerted cases;
HEM-FP on negative alerted cases; both include categorical worker identity.
Balanced error/non-error weights are followed by odds correction and validation
calibration. The unrestricted-label option expands every training/validation
case to all workers; its results must be stored in a separate output directory.
WorkerRates uses only the same observed training decisions, with per-worker
Jeffreys-smoothed constants. It receives no extra annotations.

## Groups and capacity

Age groups are <50 / >=50, following the BAF authors' datasheet Q17. The manuscript
does not specify a cutoff. Synthetic stress membership is a keyed Bernoulli draw
with probability `0.03 + 0.20 I[age>=50] + 0.08 I[income<0.3]`.
This intentionally creates imbalance and feature dependence without test labels.
The grouping rule is fixed before evaluating outcomes and is configurable.

Human budget is floor(N J/(J+1)). Balanced capacities use Uniform(0.75,1.25)
weights; skewed capacities use LogNormal(0,1) weights. Normalize to the same
budget and use largest remainders to obtain integer capacities. This isolates
capacity inequality from total staffing. The automated worker is unconstrained.

## Constraints and integer units

All cases have exactly one worker, and capacities are hard. F0 uses all pairs of
groups with expected positive mass >=5 and denominator floor 1. Expected costs
and TP contributions use nearest-integer rounding at S=10,000; group denominators
are rounded once. EO cross products are reduced by denominator gcd. Deferral and
cost parity compare each group to the batch, as written in the manuscript. F2
uses floor(alpha * group size), so it is always hard, including in soft runs.

Slack is in natural TPR-rate, deferral-rate, and mean-cost units, on a grid of
approximately 1/S (exact step recorded per constraint). The integer objective is
scaled total assignment cost plus scaled slack penalties. Effective penalties
after coefficient rounding are saved. Defaults rho=100 for all three are
operational choices, not recovered manuscript parameters. Cost reference is 1
(FN-cost units); epsilon_cost is multiplied by that fixed reference.

Every solve retains incumbent objective, best bound, gap, wall time, status,
optimality flag, slack values, raw continuous-quantity violations and rounding
bounds. Raw continuous fairness is NEVER claimed exactly when integer rounding
or positive slack allows a violation. TP rounding error is bounded by n_g/(2S);
cost objective error by N/(2S). Quantization is monotone but can create ties.
No feasible incumbent raises an exception; experiment orchestration records the
failed batch/trial, continues other scenarios, then exits unsuccessfully.

Default solver is CP-SAT, 300 seconds, one search worker and a fixed seed.
Wall-clock limited incumbents can vary with hardware despite fixed seeds. Record
versions/hardware and optimality status; do not describe timed-out runs as exact
replications. Complete scenarios are checkpointed. Changed code/configuration/
data/environment requires a new output directory to prevent mixing runs.

## Baselines and evaluation

OC uses h(x); FR rejects every alerted application, i.e. predicts fraud for all.
FR is not an infeasible requirement to defer all alerts to humans. Random samples
uniformly among currently available workers including automation; OvA greedily
selects the cheapest available worker in the same seeded batch order. DeCCaF
optimizes estimated total cost with capacities and no fairness. WorkerRates
uses the same global assignment with constant estimated human error rates.
All eight main methods share each trial's models, observations, cases, expert
decisions and capacities.

Primary utility is realised cost per 100 **alerts**, matching the paper tables.
An additional full-stream cost treats unalerted cases as accepted/negative.
Realised EO is undefined when a compared group lacks positives. The EO reliability
analysis compares expected and realised gaps on the SAME eligible groups.
Correlations are descriptive across batches; repeated cases across trials mean
they are not independent observations for a significance test.

Reported deferral and cost disparities are pairwise, while constraints compare to
batch averages. Concentration follows the manuscript metric: max fraction of a
group's human deferrals sent to one expert. F2 uses all group alerts instead.
Both quantities are saved. A group with zero deferrals has undefined human
concentration; all-automated methods get NA, not a fabricated zero.
ECE uses 10 equal-width bins, weighted by bin sample fraction; Brier is unweighted
mean squared error. Both are reported by group for all test cases and alerts.

## Trials, summaries and sweeps

Trial seeds are SHA256-derived from master seed 20260924 and purpose labels.
They are not selected for performance. Each trial refits models, draws a new
expert pool, observations, capacity schedule and test batching on the same fixed
temporal data. CI: two-sided Student t interval for the mean of 25 trial-level
metrics (df=24). This measures simulation/training variability conditional on
the fixed dataset, not uncertainty over populations of real humans.
Never treat batches as independent trials. Keep missing/failure counts; incomplete
scenarios are labelled and cannot be published as complete 25-trial results.
Win rate uses strictly lower realised cost in paired trials; ties are not wins.

The seed derivation is `seed_for(master, "trial", trial)` for trial IDs 0–24;
purpose labels derive separate random streams from that trial seed:

| Purpose label | What varies across trials |
|---|---|
| `validation` | Row permutation into month-6 selection/calibration halves |
| `alert`, `risk` | Upstream/downstream LightGBM and Optuna seeds |
| `hem` (+ FN/FP offset) | Worker-model fitting and Optuna search |
| `experts` | Structured expert characteristics and case-keyed decision draws |
| `observations` | Which expert supplies each restricted observed decision |
| `groups` | Synthetic grouping only; age grouping remains fixed |
| `batches` | Permutation of the same trial's alert set into batches |
| `capacity`, batch, size, regime | Human capacity realization |
| `random`, batch | Random baseline routing |
| `solver`, batch | CP-SAT search |

Models/validation splits are shared across a trial's routing policies; the
upstream and automated models are also shared across alert rates/team sizes at
the same trial/lambda. The data itself is never resampled into independent BAF
datasets. All CIs use `mean ± t(.975,n-1) * sd(ddof=1)/sqrt(n)`, with n=25/df=24
when all 25 values are defined. Undefined metrics keep explicit missing counts.

Before paired comparisons, the independent post-evaluation verifier checks
exact saved case IDs/order, group membership, model/expert bundle, observed
expert-label hashes, trial seed, and seeded capacities for each method. It
replays realised decisions and estimates against that shared bundle. Different
assignments are expected; identical toy assignments establish no empirical
claim. WorkerRates is an intentional estimator ablation with the same observed
labels; FR changes the automatic decision rule. Neither receives extra data.

Optimisation `expected_assignment_cost` and `expected_eo` remain separate from
evaluation `cost_per100`, `realised_eo`, `delta_eo`, and `delta_cost`. The solver
`objective` additionally includes integer rounding and slack penalties. It must
never populate a realised cost column. Raw assignments retain selected-worker
FN/FP estimates; frozen bundles retain every candidate's estimates. The verifier
checks both cost formulas and the group metrics independently of solver output.

Main experiments cover all six alert-rate/cost regimes. Group sensitivity also
uses both group rules; capacity sensitivity uses both staffing regimes. Ablations
turn EO off to isolate Def, Cost, Conc, and their combination. The main FairDefer
settings include EO at .02/.05 and routing safeguards. The Pareto sweep has 64
configurations plus DeCCaF, computes paired normalized contrasts, and retains
nondominated mean contrasts. Missing/zero denominators are explicit.

Scalability uses the fixed ar=.15, lambda=.057, age/balanced scenario, with 25
trials for each N in {50,100,200,500,1000}, J in {5,10,25,50}. Each trial uses one
distinct-case batch from the BAF held-out alert population. Record median and p95
solve times across all attempts, median gap among feasible runs, optimal and
feasible fractions. Model fitting time is excluded from solve time. No paper
runtime is used as a target or time measurement.
