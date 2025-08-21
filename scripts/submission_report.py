"""Derive submission reporting solely from sealed included evidence. No experiments."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import numpy as np
import pandas as pd

from baf_verification import CI, md_table
from fairdefer.reporting import aggregate_trials, format_ci, write_table, tex_escape
from fairdefer.utils import digest, json_write
from validate_frozen_predictions import verify_main
from eo_reconciliation import accepted_evidence
from submission_scope import load_decision
from submission_phase_audit import verify_certificate

METRICS = ("cost_per100", "delta_eo", "delta_def", "delta_cost", "delta_conc")
HEADERS = ["Cost/100", r"$\Delta_{EO}$", r"$\Delta_{def}$", r"$\Delta_{cost}$", r"$\Delta_{conc}$"]


def phases_for_submission(out):
    decision = load_decision(out)
    choice = json.loads((out / "audit/submission/scalability_scope_decision.json").read_text())
    phases = list(decision["included_required"])
    if choice["decision"] == "RUN_FULL_FROZEN_GRID":
        phases.append("scalability")
    elif choice["decision"] != "OMIT_ENTIRE_CLASS":
        raise ValueError("Scalability scope is not decided")
    return phases


def status_summary(frame):
    """Disjoint CP-SAT statuses, overlapping time-limit indicator, no dropped failures."""
    f = frame[frame.solver_status != "NOT_APPLICABLE"]
    gaps = f.optimality_gap.dropna()
    return dict(routing_solves=len(f), optimal=int(f.solver_status.eq("OPTIMAL").sum()),
        feasible_not_proven_optimal=int(f.solver_status.eq("FEASIBLE").sum()),
        unknown_without_incumbent=int((f.solver_status.eq("UNKNOWN") & ~f.feasible).sum()),
        infeasible=int(f.solver_status.eq("INFEASIBLE").sum()),
        model_invalid=int(f.solver_status.eq("MODEL_INVALID").sum()),
        other_status=int((~f.solver_status.isin(["OPTIMAL","FEASIBLE","UNKNOWN","INFEASIBLE","MODEL_INVALID"])).sum()),
        timed_out_by_runtime_rule=int(f.timeout_by_runtime_rule.sum()),
        termination_reason_unknown=int(f.termination_reason_unknown.sum()),
        runtime_median=f.runtime_seconds.median(), runtime_p95=f.runtime_seconds.quantile(.95),
        runtime_max=f.runtime_seconds.max(), gap_median=gaps.median(), gap_p95=gaps.quantile(.95),
        gap_max=gaps.max(), gap_available_n=len(gaps), gap_unavailable_n=len(f)-len(gaps))


def slack_conditions(inventory, trials):
    keys = ["experiment","scenario"]
    f = inventory.merge(trials[keys+["alert_rate","lambda","method","grouping","capacity_regime",
        "batch_size","experts","epsilon_eo","epsilon_def","epsilon_cost"]], on=keys, validate="many_to_one")
    rows = []
    grouping = ["experiment","alert_rate","lambda","method","grouping","capacity_regime","batch_size","experts"]
    for key, group in f.groupby(grouping, dropna=False):
        for kind, column in (("eo","epsilon_eo"),("def","epsilon_def"),("cost","epsilon_cost")):
            if not group[column].notna().any():
                continue
            valid = group[group.feasible]
            values = np.array([sum(v for k,v in json.loads(s).items() if k.startswith(kind+":"))
                               for s in valid.slack_values])
            violations = np.array([max([v for k,v in json.loads(s).items() if k.startswith(kind+":")], default=0)
                                  for s in valid.actual_violations])
            rows.append({**dict(zip(grouping,key)), "constraint":kind,
                "nominal_tolerance":group[column].dropna().iloc[0],
                "batch_records":len(group), "feasible_batches":len(valid), "failed_batches":len(group)-len(valid),
                "positive_slack_batches":int((values>0).sum()),
                "positive_slack_fraction":float((values>0).mean()) if len(values) else np.nan,
                "slack_mean":values.mean() if len(values) else np.nan,
                "slack_median":float(np.median(values)) if len(values) else np.nan,
                "slack_max":values.max() if len(values) else np.nan,
                "continuous_tolerance_exceedances":int((violations>1e-12).sum()),
                "continuous_excess_max":violations.max() if len(values) else np.nan})
    return pd.DataFrame(rows)


def ci_cell(row, metric):
    """Always display actual finite n when below the planned trial count."""
    value = format_ci(row, metric)
    n = int(row[metric+"_n"])
    if n != 25:
        value += f" (n={n})"
    return value


def make_tables(root, summary, corr, cal, solvers, scaling, paired):
    root.mkdir(parents=True, exist_ok=True)
    main = summary[summary.experiment=="main"]
    methods = ["FR","OC","Random","OvA","DeCCaF","WorkerRates","FairDefer-0.02","FairDefer-0.05"]
    rows = []
    for (ar,lam), f in main.groupby(["alert_rate","lambda"]):
        rows.append([f"{ar:g}",f"{lam:g}"]+[ci_cell(f[f.method==m].iloc[0],"cost_per100") for m in methods])
    write_table(root/"main_costs.tex", ["Nominal ar",r"$\lambda$",*methods], rows)
    main_subset = main[main.method.isin(["DeCCaF","OvA","FairDefer-0.02","FairDefer-0.05"])]
    for name,f,extra in (("operating_points",main_subset,[]),
        ("ablation",summary[summary.experiment=="ablation"],[]),
        ("group_sensitivity",summary[summary.experiment=="groups"],["grouping"]),
        ("capacity_sensitivity",summary[summary.experiment=="capacities"],["capacity_regime"])):
        rows = [[f"{r.alert_rate:g}",f"{r['lambda']:g}",*[tex_escape(r[k]) for k in extra],tex_escape(r.method),
                 str(int(r.trials_complete))]+[ci_cell(r,m) for m in METRICS] for _,r in f.iterrows()]
        write_table(root/f"{name}.tex", ["ar",r"$\lambda$",*extra,"Policy","Complete n",*HEADERS], rows)
        # Existing, pre-test illustrative regimes from build_paper.py. Full tables remain above.
        if name in ("ablation","group_sensitivity"):
            lam = .057 if name=="ablation" else .285
            compact = f[np.isclose(f.alert_rate,.15)&np.isclose(f["lambda"],lam)]
            write_table(root/f"{name}_compact.tex", [*extra,"Policy","Complete n",*HEADERS],
                [[*[tex_escape(r[k]) for k in extra],tex_escape(r.method),str(int(r.trials_complete))]
                 +[ci_cell(r,m) for m in METRICS] for _,r in compact.iterrows()])
    proposed = corr[corr.method.str.startswith("FairDefer")]
    write_table(root/"eo_reliability.tex",["ar",r"$\lambda$","Policy","Eligible","Excluded","Pearson","Spearman"],
        [[f"{r.alert_rate:g}",f"{r['lambda']:g}",r.method,str(int(r.n)),str(int(r.excluded_batches)),
          f"{r.pearson:.4f}",f"{r.spearman:.4f}"] for _,r in proposed.iterrows()])
    whole = cal[(cal.level=="group")&(cal.scope=="all_test")&(cal.grouping=="age")]
    write_table(root/"calibration.tex", ["ar",r"$\lambda$","Age group","Cases","ECE","Brier"],
        [[f"{r.alert_rate:g}",f"{r['lambda']:g}",str(int(r.group)),str(int(r.sample_n_min)),
          ci_cell(r,"ece"),ci_cell(r,"brier")] for _,r in whole.iterrows()])
    write_table(root/"solver_behaviour.tex",["Phase","Calls","Optimal","Feasible","Unknown","Median s","p95 s","Max gap"],
        [[r.experiment,str(int(r.routing_solves)),str(int(r.optimal)),str(int(r.feasible_not_proven_optimal)),
          str(int(r.unknown_without_incumbent)),f"{r.runtime_median:.3f}",f"{r.runtime_p95:.3f}",f"{100*r.gap_max:.3f}\\%"]
         for _,r in solvers.iterrows()])
    if len(scaling):
        write_table(root/"scalability.tex",["Batch","Experts","n","Median s","p95 s","Optimal","Feasible","Median gap","Max gap"],
            [[str(int(r.batch_size)),str(int(r.experts)),str(int(r.routing_solves)),f"{r.runtime_median:.3f}",f"{r.runtime_p95:.3f}",
              f"{r.optimal/r.routing_solves:.2f}",f"{(r.optimal+r.feasible_not_proven_optimal)/r.routing_solves:.2f}",
              f"{100*r.gap_median:.3f}\\%",f"{100*r.gap_max:.3f}\\%"] for _,r in scaling.iterrows()])
    write_table(root/"paired_costs.tex",["ar",r"$\lambda$","Policy","Baseline","Paired difference","Win fraction"],
        [[f"{r.alert_rate:g}",f"{r['lambda']:g}",r.method,r.baseline,
          format_ci(r,"cost_difference"),f"{r.win_rate:.2f}"] for _,r in paired.iterrows()])


def generate(out):
    out = Path(out)
    if (out/"submission_evidence_manifest.json").exists():
        raise ValueError("Submission evidence is sealed; reporting may only replay in a separate directory")
    phases = phases_for_submission(out)
    verify_main(out)
    eo_record, eo_counts, corr, contrasts = accepted_evidence(out)
    certificates = {p:verify_certificate(out,p) for p in phases if p!="main"}
    root = out/"submission"
    for folder in ("processed","tables","figures"):
        (root/folder).mkdir(parents=True,exist_ok=True)
    sources = {}
    def read(path):
        sources[str(path)] = digest(path)
        return pd.read_csv(path)
    trials = pd.concat([read(out/"audit/main_stage/processed/trials.csv")]+
        [read(out/"audit/submission"/p/"trials.csv") for p in phases if p!="main"],ignore_index=True)
    if not set(trials.experiment)==set(phases) or trials.duplicated(["experiment","scenario"]).any():
        raise ValueError("Unexpected/duplicate included trial identities")
    summary = aggregate_trials(trials,25)
    sealed_main = read(out/"audit/main_stage/processed/summary.csv")
    pd.testing.assert_frame_equal(summary[summary.experiment=="main"].reset_index(drop=True),sealed_main,
                                  check_dtype=False,check_exact=False,atol=1e-12,rtol=1e-12)
    inventory = pd.concat([read(out/"audit/main_stage/solver_inventory.csv")]+
        [read(out/"audit/submission"/p/"solver_inventory.csv") for p in phases if p!="main"],ignore_index=True)
    solvers = pd.DataFrame([{"experiment":p,**status_summary(f)} for p,f in inventory.groupby("experiment")])
    solvers = pd.concat([solvers,pd.DataFrame([{"experiment":"all included",**status_summary(inventory)}])],ignore_index=True)
    slack = slack_conditions(inventory,trials)
    scaling = pd.DataFrame()
    if "scalability" in phases:
        f = inventory[inventory.experiment=="scalability"].merge(trials[trials.experiment=="scalability"]
            [["scenario","batch_size","experts"]],on="scenario",validate="many_to_one")
        scaling = pd.DataFrame([{"batch_size":n,"experts":j,**status_summary(g)} for (n,j),g in f.groupby(["batch_size","experts"])])
    paired = read(out/"audit/main_stage/audit/paired_comparisons.csv")
    if not paired.paired_trials.eq(25).all():
        raise ValueError("Incomplete main pairs")
    alerts = read(out/"audit/main_stage/audit/test_alerts.csv")
    alert_summary = alerts.groupby(["alert_rate","lambda"]).agg(trials=("trial","size"),
        realised_rate_min=("realised_alert_rate","min"),realised_rate_max=("realised_alert_rate","max"),
        alerts_min=("alerted_test_n","min"),alerts_max=("alerted_test_n","max"),
        fraud_min=("alerted_fraud_n","min"),fraud_max=("alerted_fraud_n","max"),
        prevalence_min=("alerted_fraud_prevalence","min"),prevalence_max=("alerted_fraud_prevalence","max")).reset_index()
    cal = read(out/"audit/prediction_validation/calibration_summary.csv")
    months = read(out/"audit/month_age_distributions.csv")
    monthly = months.groupby("month").agg(n=("n","sum"),fraud_n=("fraud_n","sum")).reset_index()
    monthly["prevalence"] = monthly.fraud_n/monthly.n
    workloads = read(out/"audit/submission/capacities/audit/capacity_workloads.csv")
    human = workloads[workloads.worker>0]
    cap = human.groupby(["alert_rate","lambda","capacity_regime","method","trial","batch"]).agg(
        total_capacity=("capacity","sum"),human_load=("load","sum"),min_capacity=("capacity","min"),
        max_capacity=("capacity","max"),sd_capacity=("capacity","std")).reset_index()
    cap["utilization"] = cap.human_load/cap.total_capacity
    cap_summary = cap.groupby(["alert_rate","lambda","capacity_regime","method"]).agg(
        batches=("batch","size"),total_capacity_min=("total_capacity","min"),total_capacity_max=("total_capacity","max"),
        utilization_mean=("utilization","mean"),utilization_min=("utilization","min"),utilization_max=("utilization","max"),
        worker_capacity_min=("min_capacity","min"),worker_capacity_max=("max_capacity","max")).reset_index()
    coverage = pd.DataFrame([{"phase":p,**{k:json.loads((out/f"audit/{p}_results_manifest.json").read_text())[k]
        for k in ("planned_scenarios","accounted_scenarios","complete_scenarios","failed_scenarios")}} for p in phases])
    outputs = {"trials":trials,"summary":summary,"solver_inventory":inventory,"solver_summary":solvers,
        "slack":slack,"scalability":scaling,"paired_comparisons":paired,"paired_tradeoffs":contrasts,
        "test_alerts":alerts,"alert_summary":alert_summary,"calibration_summary":cal,"eo_correlations":corr,
        "monthly_counts":monthly,"month_group_counts":months,"capacity_workloads":workloads,
        "capacity_batch_summary":cap,"capacity_summary":cap_summary,"completeness":coverage,
        "unavailable_trials":trials[~trials.complete]}
    group_rows=[]
    for _,row in trials[trials.experiment=="groups"].iterrows():
        path=out/"raw/groups"/row.scenario/"assignments.parquet"
        saved=pd.read_parquet(path,columns=["group","label_eval"])
        sources[str(path)]=digest(path)
        for group,part in saved.groupby("group"):
            group_rows.append({"scenario":row.scenario,"trial":row.trial,"alert_rate":row.alert_rate,
                "lambda":row["lambda"],"grouping":row.grouping,"method":row.method,
                "group":group,"n":len(part),"positive_n":int(part.label_eval.sum()),
                "source_artifact":str(path)})
    outputs["group_sizes"]=pd.DataFrame(group_rows)
    for name,frame in outputs.items():
        frame.to_csv(root/"processed"/(name+".csv"),index=False)
    for source,dest in (("eo_batches.csv","eo_scatter_source.csv"),("eo_reliability.pdf","eo_reliability.pdf")):
        path=out/"audit/prediction_validation"/source
        sources[str(path)]=digest(path)
        (root/"figures"/dest).write_bytes(path.read_bytes())
    make_tables(root/"tables",summary,corr,cal,solvers,scaling,paired)
    json_write(root/"processed/sources.json",sources)
    lines=["# Submission verification report", "",
        "Deadline-amended submission only. The originally planned full study is NOT complete. Pareto (9,750 planned evaluations) was excluded before results existed for deadline/compute reasons. No reduced grid or outcome-selected subset is substituted.",
        "", "## Completeness", md_table(coverage),
        "Failed full-trial metrics are unavailable, not zero. All five failed ablation records and every partial batch remain sealed. UNKNOWN without an incumbent is not proven infeasibility. No experimental retry was performed by the submission workflow.",
        "", "## Temporal integrity and dataset", md_table(monthly),
        "Months 0–3 upstream training; 4–5 downstream/HEM training; 6 tuning/calibration/threshold selection; 7 held-out evaluation. Month-7 labels were parsed for validity checks but excluded from all audited fitting, calibration, tuning, threshold, fairness-parameter and configuration-selection paths. The audit is retrospective, not proof of literal inaccessibility. See audit/leakage_audit.json and certified phase input audits.",
        "", "## Alerting",md_table(alert_summary),
        "Month-6 selection-score quantile(1-ar, method=higher), then score>=threshold including ties. Thresholds frozen for month 7; nominal rates are not held-out quotas. All 150 trial/regime thresholds/counts/fraud counts/prevalences are in submission/processed/test_alerts.csv.",
        "", "## Statistical interpretation",CI,
        "All included original trials retained. Descriptive n<25 summaries explicitly identify available n and cannot support a complete 25-pair comparison. The primary Cost/100 denominator is alerted cases. Expected assignment cost and CP-SAT penalized objective are separate from realised test cost. EO trial gaps and eligible-batch proxy reliability also have distinct populations.",
        "", "## Main utility and routing fairness",md_table(summary[summary.experiment=="main"][["alert_rate","lambda","method"]+[m+s for m in METRICS for s in ("_mean","_ci95_half","_n")]]),
        "", "## Pairing", "The sealed main audit verified 150 trial-regime groups, including alerts, experts/observations, capacities, batch order, groups, risks and seeds. All paired comparisons below have 25 valid pairs. Later-phase pairing evidence remains in audit/submission/PHASE/audit/; no incomplete ablation pairs are promoted to complete comparisons.",md_table(paired),
        "Signed absolute/relative utility and individual fairness differences: submission/processed/paired_tradeoffs.csv. These are descriptive paired results, not formal significance tests.",
        "", "## EO reliability",md_table(corr),json.dumps(eo_counts,sort_keys=True),
        "No pooling, redefinition, filtering or recalibration was introduced. All eligible and excluded batch records and reasons are retained in eo_scatter_source.csv; positive counts/masses in audit/prediction_validation/eo_group_counts_mass.csv. Weak batchwise proxy prediction is distinct from mean realised EO reduction. The original closely-tracks claim is CONTRADICTED.",
        "", "## Calibration",md_table(cal),
        "Ten equal-width bins; frozen month-6 calibration. Overall whole-test ECE: Not available from retained frozen outputs. Group ECEs are not averaged. Whole-test Brier is reconstructed additively; overall alerted ECE is available. All 25 trial values retained in audit/prediction_validation/.",
        "", "## Solver audit",md_table(solvers),
        "Time-limit flags follow the already recorded runtime rule and overlap status counts; exact nonoptimal termination causes were not saved. Runtime summaries include failed solves. OPTIMAL and FEASIBLE remain separate.",
        "", "## Slack and continuous tolerance",md_table(slack),
        "Main FairDefer has no positive slack; its 257 expected-EO excesses are within saved integer-rounding bounds (see original main audit). Neither zero slack nor an integer feasible solution guarantees exact continuous or realised fairness. Nominal tolerance, slack, continuous excess and realised gaps are separate fields.",
        "", "## Ablation, group and capacity sensitivity",md_table(summary[summary.experiment.isin(["ablation","groups","capacities"])][["experiment","alert_rate","lambda","grouping","capacity_regime","method","trials_complete"]+[m+s for m in METRICS for s in ("_mean","_ci95_half","_n")]]),
        "Ablation All enables Def, Cost and Conc, not EO. Cost parity acts on expected cost, and the F2 denominator (all group alerts) differs from consultation concentration (human consultations). No guarantee of uniformly lower realised disparities follows.",
        "Exact per-trial protected-group sizes/positive counts for both grouping definitions: submission/processed/group_sizes.csv. No regrouping or change to routing was performed to derive these descriptive counts.",
        "", "## Capacity distribution and utilization",md_table(cap_summary),
        "Includes partial final batches; per-worker capacity/load records are preserved. Both regimes have the same frozen total budget floor(N*J/(J+1)); only its distribution differs.",
        "", "## Dedicated scalability",md_table(scaling),
        "Full unchanged 5-by-4 grid, 25 repetitions per cell, if admitted by the immutable time-budget decision. Measurements concern one batch per trial, nominal ar=.15, lambda=.057, and the frozen FairDefer .05 setting; no broader workload extrapolation.",
        "", "## Limitations and pending publication gates",
        "Synthetic experts; fixed BAF dataset and one final temporal month; correlated reused examples across trials; worker-model error and fairness-proxy assumptions; rounding; time-limited incumbents and UNKNOWN; unavailable whole-test overall ECE; retrospective leakage audit and schema label parsing. This report alone does not authorize a final paper. Claim audit, pre-seal full tests, submission evidence seal, manuscript consistency and post-update full tests remain mandatory.",
        "", "## Provenance",f"Main manifest SHA256: {digest(out/'audit/main_results_manifest.json')}. EO manifest SHA256: {digest(out/'audit/prediction_validation/manifest.json')}.",
        "All phase raw seals and certificates are preserved; source/config hashes remain the original freeze. No main or EO evidence is overwritten. Derived-source hashes: submission/processed/sources.json."]
    (out/"audit/submission_verification_report.md").write_text("\n\n".join(lines)+"\n")
    print(json.dumps({"included":phases,"planned":int(coverage.planned_scenarios.sum()),
        "completed":int(coverage.complete_scenarios.sum()),"failed":int(coverage.failed_scenarios.sum()),
        "manuscript_modified":False},indent=2))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--results",type=Path,default=Path("results/baf_corrected"))
    generate(parser.parse_args().results)
