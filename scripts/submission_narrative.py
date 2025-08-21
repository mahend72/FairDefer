"""Generate evidence-linked manuscript fragments before the publication gate."""
import argparse
import json
from pathlib import Path

import pandas as pd

from fairdefer.utils import digest, json_write


def build(out, destination=None):
    out=Path(out)
    if destination is None and (out/"submission_evidence_manifest.json").exists():
        raise ValueError("Submission fragments are sealed")
    root=out/"submission"
    p=root/"processed"
    frames={name:pd.read_csv(p/(name+".csv")) for name in
        ("summary","paired_tradeoffs","paired_comparisons","eo_correlations","monthly_counts",
         "completeness","solver_summary","scalability","slack","alert_summary")}
    facts={}
    def fact(name,value,source,selector,fmt=".4f"):
        rendered=str(int(value)) if fmt=="int" else format(float(value),fmt)
        facts[name]={"value":float(value),"rendered":rendered,"artifact":str(p/(source+".csv")),
                     "artifact_sha256":digest(p/(source+".csv")),"selector":selector}
    monthly=frames["monthly_counts"]
    test=monthly[monthly.month==7].iloc[0]
    for name,value in (("TestCases",test.n),("TestFrauds",test.fraud_n),
        ("DatasetCases",monthly.n.sum()),("DatasetFrauds",monthly.fraud_n.sum())):
        fact(name,value,"monthly_counts",name,"int")
    fact("TestPrevalence",100*test.prevalence,"monthly_counts","month=7; prevalence*100")
    coverage=frames["completeness"]
    for name,col in (("Planned","planned_scenarios"),("Completed","complete_scenarios"),("Failed","failed_scenarios")):
        fact(name,coverage[col].sum(),"completeness","sum "+col,"int")
    main=frames["summary"].query("experiment == 'main'")
    means=main.pivot(index=["alert_rate","lambda"],columns="method",values="cost_per100_mean")
    fact("DeCCaFLowest",(means.DeCCaF==means.min(axis=1)).sum(),"summary","main: DeCCaF lowest point mean including ties","int")
    contrast=frames["paired_tradeoffs"]
    for suffix,method in (("Tight","FairDefer-0.02"),("Loose","FairDefer-0.05")):
        f=contrast[(contrast.method==method)&(contrast.baseline=="DeCCaF")]
        for metric,short in (("delta_eo","EO"),("delta_def","Def"),("delta_cost","CostGap"),("delta_conc","Conc")):
            fact(short+"Lower"+suffix,(f[metric+"_difference_mean"]<0).sum(),"paired_tradeoffs",method+" vs DeCCaF: "+metric+" difference <0","int")
        for endpoint,op in (("Min","min"),("Max","max")):
            fact("CostDiff"+endpoint+suffix,getattr(f.cost_per100_difference_mean,op)(),"paired_tradeoffs",method+" vs DeCCaF absolute difference "+op)
            fact("RelativeDiff"+endpoint+suffix,100*getattr(f.relative_cost_difference_mean,op)(),"paired_tradeoffs",method+" vs DeCCaF mean paired relative difference percent "+op)
        wins=frames["paired_comparisons"]
        wins=wins[(wins.method==method)&(wins.baseline=="OvA")]
        fact("WinMin"+suffix,wins.win_rate.min(),"paired_comparisons",method+" vs OvA minimum strict-win fraction",".2f")
        fact("WinMax"+suffix,wins.win_rate.max(),"paired_comparisons",method+" vs OvA maximum strict-win fraction",".2f")
    corr=frames["eo_correlations"]
    proposed=corr[corr.method.str.startswith("FairDefer")]
    fact("EOEligible",corr.n.sum(),"eo_correlations","sum eligible all methods","int")
    fact("EOExcluded",corr.excluded_batches.sum(),"eo_correlations","sum excluded all methods","int")
    for metric in ("pearson","spearman"):
        for endpoint,op in (("Min","min"),("Max","max")):
            fact(metric.capitalize()+endpoint,getattr(proposed[metric],op)(),"eo_correlations","FairDefer strata "+metric+" "+op)
    for label,field in (("Solves","routing_solves"),("Optimal","optimal"),("Feasible","feasible_not_proven_optimal"),
        ("Unknown","unknown_without_incumbent"),("Infeasible","infeasible"),("AtLimit","timed_out_by_runtime_rule")):
        r=frames["solver_summary"].query("experiment == 'all included'").iloc[0]
        fact(label,r[field],"solver_summary","all included "+field,"int")
    scaling=frames["scalability"]
    for label,n,j in (("Large",1000,50),("SmallHard",50,50)):
        r=scaling[(scaling.batch_size==n)&(scaling.experts==j)].iloc[0]
        for short,field in (("Median","runtime_median"),("Pninetyfive","runtime_p95"),("Gap","gap_median")):
            fact(label+short,r[field]*(100 if field=="gap_median" else 1),"scalability",f"N={n}, J={j}: {field}",".3f")
        fact(label+"Optimal",r.optimal,"scalability",f"N={n}, J={j}: optimal","int")
    fact("ScalingOptimal",scaling.optimal.sum(),"scalability","sum optimal","int")
    fact("ScalingFeasible",scaling.feasible_not_proven_optimal.sum(),"scalability","sum feasible nonoptimal","int")
    fact("MaxGap",100*frames["solver_summary"].query("experiment == 'all included'").iloc[0].gap_max,
         "solver_summary","all included maximum gap percent",".3f")
    slack=frames["slack"]
    f=slack[(slack.experiment=="main")&(slack.constraint=="eo")]
    fact("MainRoundingCount",f.continuous_tolerance_exceedances.sum(),"slack","main EO exceedances","int")
    fact("MainRoundingMax",f.continuous_excess_max.max(),"slack","main EO maximum continuous excess",".8f")
    fact("PositiveSlack",slack.positive_slack_batches.sum(),"slack","sum positive constraint-batch slack counts","int")
    for nominal,label in ((.05,"Low"),(.15,"High")):
        f=frames["alert_summary"][frames["alert_summary"].alert_rate==nominal]
        for endpoint,op,field in (("Min","min","realised_rate_min"),("Max","max","realised_rate_max")):
            fact("Alert"+label+endpoint,100*getattr(f[field],op)(),"alert_summary",f"nominal {nominal} realised percentage {op}",".3f")
    target=Path(destination) if destination is not None else root
    (target/"processed").mkdir(parents=True,exist_ok=True)
    json_write(target/"processed/prose_facts.json",facts)
    (target/"facts.tex").write_text("% Generated numerical facts; traceability: processed/prose_facts.json\n"+
        "\n".join("\\newcommand{\\FD"+name+"}{"+r["rendered"]+"}" for name,r in facts.items())+"\n")
    prefix=root.as_posix()
    def table(name,caption,label):
        return ("\\begin{table*}[t]\n\\centering\\scriptsize\n\\caption{"+caption+"}\n\\label{"+label+"}\n"
            "\\resizebox{\\textwidth}{!}{\\input{"+prefix+"/tables/"+name+".tex}}\n\\end{table*}\n")
    body=r"""\section{Results}
\label{sec:results}
The deadline-amended evidence set accounts for \FDPlanned{} trial-policy evaluations: \FDCompleted{} completed and \FDFailed{} failed ablations. All failed observations are retained. The main study, group and capacity sensitivity, and the complete dedicated scalability grid are sealed. The unexecuted broad parameter sweep is not submission evidence. We report descriptive Student-t intervals over fixed-data model/simulation trials, not statistical significance or population-sampling uncertainty.

\subsection{Utility and operating-point trade-off}
\label{sec:results-capacity}
Table~\ref{tab:main_costs_merged} reports realised cost per 100 alerts, not the expected CP-SAT objective. DeCCaF has the lowest point mean among evaluated methods in \FDDeCCaFLowest{} of six regimes, rather than every regime. Against OvA, strict paired cost-win fractions range from \FDWinMinTight{} to \FDWinMaxTight{} for FairDefer .02 and from \FDWinMinLoose{} to \FDWinMaxLoose{} for .05. The complete paired differences and intervals are retained in the submission artifacts. These comparisons concern the implemented greedy pointwise baseline; they are not evidence against every published OvA training procedure.

Relative to DeCCaF, mean paired realised Cost/100 differences range from \FDCostDiffMinTight{} to \FDCostDiffMaxTight{} for .02 and from \FDCostDiffMinLoose{} to \FDCostDiffMaxLoose{} for .05. Mean paired relative changes range from \FDRelativeDiffMinTight{}\% to \FDRelativeDiffMaxTight{}\% and from \FDRelativeDiffMinLoose{}\% to \FDRelativeDiffMaxLoose{}\%, respectively. The two frozen EO settings constitute a limited operating-point comparison, not a Pareto frontier. Expected-cost minimisation does not guarantee the lowest realised held-out cost; worker estimation, integer rounding and finite search further separate these quantities.

\subsection{Separate fairness dimensions}
\label{sec:results-fairness}
Against DeCCaF, FairDefer .02 has lower mean realised EO in \FDEOLowerTight{} of six regimes and .05 in \FDEOLowerLoose{}. Mean deferral disparity is lower in \FDDefLowerTight{} and \FDDefLowerLoose{} regimes, respectively. Realised cost disparity and consultation concentration do not improve uniformly. In particular, consultation concentration is higher than OvA in every main regime for both settings. Table~\ref{tab:cost_fairness_tradeoff} keeps the dimensions separate. A constraint on expected group cost is not a constraint on realised group cost; F2 also caps assignments relative to all group alerts, whereas the reported concentration denominator is human consultations.

\subsection{EO proxy reliability and calibration}
\label{sec:eo_reliability_short}
The sealed batch analysis retains \FDEOEligible{} eligible records and \FDEOExcluded{} exclusions across all main methods. Every exclusion has fewer than two groups meeting the frozen expected-positive-mass rule. Both gaps use the same eligible groups, with the original denominator floor and eligibility threshold. Correlations are computed separately by method and operating regime, not pooled across settings or filtered after observing outcomes.
For the FairDefer strata, Pearson correlations range from \FDPearsonMin{} to \FDPearsonMax{} and Spearman correlations from \FDSpearmanMin{} to \FDSpearmanMax{} (Table~\ref{tab:eo_reliability_short}). This does not support batchwise predictive reliability of the expected-EO proxy. Reductions in mean realised EO relative to a baseline are a separate result: a proxy may influence aggregate routing outcomes without being a reliable batch-level assurance estimator. The descriptive correlations reuse BAF cases across trials and have no predefined correlation confidence interval.

Table~\ref{tab:calibration} reports whole-test age-group ECE and Brier scores under the frozen ten-bin procedure. Whole-test overall ECE is not available from retained frozen outputs; averaging group ECE would be invalid. Whole-test overall Brier and alerted-set overall calibration are retained in machine-readable artifacts. No recalibration or rescoring was undertaken to fill the missing ECE.

\subsection{Routing-constraint ablations}
\label{sec:ablation}
The ablation compares no fairness, Only Def, Only Cost, Only Conc and All; EO is disabled in this particular experiment. The compact example in Table~\ref{tab:ablation} uses the predeclared illustrative regime; all six regimes and metric-specific sample counts are in the evidence package. Individual constraints do not produce a uniform improvement across realised disparities. In this example, Only Conc does not reduce the reported consultation concentration, and adding all safeguards does not dominate the single-constraint policies on every metric.

Five full-trial observations are unavailable after at least one required batch returned UNKNOWN without an incumbent. The All condition at nominal ar=.05, $\lambda=.285$ has $n=23$; All at ar=.15, $\lambda=.285$, Only Cost at ar=.15, $\lambda=.285$, and Only Cost at ar=.05, $\lambda=.0114$ have $n=24$. Their available-case intervals are explicitly descriptive and are not complete paired comparisons against $n=25$ policies. No trial metrics were imputed and no failed solve was retried to obtain a favourable outcome.

\subsection{Group and capacity sensitivity}
\label{sec:group_capacity}
Age and the frozen imbalanced synthetic grouping are evaluated in all six regimes (Table~\ref{tab:group_def} illustrates the predeclared example). Deferral disparities are lower for FairDefer .05 than DeCCaF under both group definitions; effects on realised EO, cost disparity and consultation concentration are mixed. Synthetic-group EO worsens in one operating regime. These results do not establish uniform robustness to protected-group definitions.

Both balanced and skewed capacities use the same total human budget, varying its allocation across experts. Table~\ref{tab:capacity_sensitivity} reports all regimes. Skewed allocations increase realised costs for both evaluated policies in each regime relative to balanced allocations. FairDefer .05 lowers deferral disparity relative to DeCCaF under both capacity regimes; other fairness dimensions remain regime-dependent. Per-worker capacities, loads, utilization and partial-final-batch sizes are retained in the audit, not inferred from nominal capacity alone.

\subsection{Observed computational behaviour}
\label{sec:runtime}
The complete scalability grid contains 25 trials per batch/team-size cell, under nominal ar=.15, $\lambda=.057$ and FairDefer .05 (Table~\ref{tab:runtime_scaling}). Of its 500 solves, \FDScalingOptimal{} are proven optimal and \FDScalingFeasible{} return feasible incumbents without an optimality proof. Runtime is not monotonic in size: at $N_b=50,J=50$ the median is \FDSmallHardMedian{} seconds and the median gap is \FDSmallHardGap{}\%, while at $N_b=1000,J=50$ the median/p95 are \FDLargeMedian{}/\FDLargePninetyfive{} seconds and all \FDLargeOptimal{} solves are optimal. We do not infer a cause for this contrast from instance size alone.

Across included phases there are \FDSolves{} routing solves: \FDOptimal{} OPTIMAL, \FDFeasible{} FEASIBLE, \FDUnknown{} UNKNOWN without incumbent, and \FDInfeasible{} INFEASIBLE. The maximum recorded relative gap is \FDMaxGap{}\%. The \FDAtLimit{} runtime-at-limit flags overlap these status counts; exact termination reasons were not separately recorded. Thus neither universal near-optimality nor guaranteed return of a feasible incumbent is supported.

No feasible constrained batch uses positive recorded slack. Nevertheless, \FDMainRoundingCount{} main batches exceed the unrounded expected-EO tolerance, with maximum excess \FDMainRoundingMax{}, within their recorded integer-rounding bounds. Zero slack is not exact continuous or realised fairness satisfaction. Later-phase rounding discrepancies and all solver statuses remain in the combined audit.

\subsection{Limitations and ethical considerations}
The experts are simulated, not observed human reviewers. One fixed BAF dataset and one final temporal test month cannot establish performance across institutions or real expert teams. Student-t intervals measure model/simulation variability on shared examples rather than independent-dataset sampling. The worker error estimates and expected-fairness proxy may be misspecified; the weak/negative batchwise EO correlations limit assurance claims. Integer rounding, finite search, nonoptimal incumbents and UNKNOWN outcomes constrain operational deployment. The retrospective leakage audit supports fitting/selection exclusion, but the loader parsed test labels for schema validity and the lock is not an operating-system access barrier. Overall whole-test ECE and per-model training runtimes/warnings are not recoverable from retained artifacts. Broader parameter-frontier exploration and human-factor validation remain future work.

\section{Conclusion}
\label{sec:conclusion}
FairDefer provides a batchwise assignment formulation with heterogeneous expert capacities and explicit expected-fairness controls. In the completed BAF simulation, realised EO and deferral disparity improve in specified comparisons, while realised cost disparity and consultation concentration have mixed outcomes. The expected-EO proxy is not supported as a reliable batchwise predictor of realised EO. The evaluation also exposes nonoptimal incumbents and time-limited failures. These findings support studying individual routing safeguards and their utility trade-offs, not a claim of uniform fairness improvement, universal superiority or deployment-level fairness guarantees.
"""
    tables=[table("main_costs","Realised Cost/100 alerts; mean $\\pm$ Student-t 95\\% CI over 25 predefined trials. All eight policies and six nominal operating regimes. No expected objective is substituted for held-out cost.","tab:main_costs_merged"),
        table("operating_points","Realised utility and separate fairness dimensions at both frozen EO operating points. All rows have 25 completed trials. This is not a Pareto analysis.","tab:cost_fairness_tradeoff"),
        table("eo_reliability","Expected versus realised EO by FairDefer setting and regime. Counts are eligible/excluded batch records, not independent datasets. No pooled correlation.","tab:eo_reliability_short"),
        table("calibration","Whole-test calibration by age group (0: younger than 50; 1: at least 50), across 25 trials. ECE uses ten equal-width bins. Overall whole-test ECE is unavailable.","tab:calibration"),
        table("ablation_compact","Ablation at the predeclared illustrative regime ar=.15, $\\lambda=.057$. All denotes Def, Cost and Conc, not EO. Full six-regime results retain failed trials and metric-specific n.","tab:ablation"),
        table("group_sensitivity_compact","Group sensitivity at the predeclared illustrative regime ar=.15, $\\lambda=.285$. All six regimes are retained in submission artifacts.","tab:group_def"),
        table("capacity_sensitivity","Realised utility and fairness under balanced and skewed capacities; 25 trials per row, no failed records. Total capacity is held fixed for a given batch size.","tab:capacity_sensitivity"),
        table("scalability","Measured CP-SAT runtime and optimality under the full frozen grid. Optimal and feasible columns are fractions, gap columns are percentages. Every cell has 25 measured solves.","tab:runtime_scaling")]
    # Insert tables adjacent to their first discussion rather than at the tail.
    markers=[r"\subsection{Utility and operating-point trade-off}",r"\subsection{Separate fairness dimensions}",
        r"\subsection{EO proxy reliability and calibration}",r"\subsection{Routing-constraint ablations}",
        r"\subsection{Group and capacity sensitivity}",r"\subsection{Observed computational behaviour}"]
    for marker,blocks in zip(markers,([tables[0]],[tables[1]],[tables[2],tables[3]],[tables[4]],[tables[5],tables[6]],[tables[7]])):
        body=body.replace(marker,"\n".join(blocks)+"\n"+marker)
    figure="\\begin{figure*}[t]\n\\centering\n\\includegraphics[width=\\textwidth]{"+prefix+"/figures/eo_reliability.pdf}\n\\caption{All predefined eligible main-batch records, faceted by operating regime. Source data include excluded records and their reasons.}\n\\label{fig:eo_reliability}\n\\end{figure*}\n"
    body=body.replace(r"\subsection{Routing-constraint ablations}",figure+r"\subsection{Routing-constraint ablations}")
    (target/"results.tex").write_text("% Generated from sealed inputs; scope is the deadline-amended submission.\n"+body)
    print("Generated evidence-linked facts and draft results fragments; manuscript untouched")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results/baf_corrected"))
    build(parser.parse_args().results)
