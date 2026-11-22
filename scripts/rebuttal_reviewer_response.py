"""Build the reviewer-response package from SAVED evidence only (no CP-SAT, no sealed writes).

Outputs -> results/rebuttal_2026/f0_ablation/reviewer_response/
  reviewer_evidence_table.csv, reviewer_response_draft.md, remaining_limitations.md,
  evidence_verification.md, evidence_claims.csv

Every number in the draft is inserted from a registry computed here (placeholders); a
scan then fails on any numeric token in the prose that is neither registry-derived nor on a
short allow-list of fixed design constants.
"""
import json
from pathlib import Path
import re
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from fairdefer.utils import digest  # noqa: E402

SEALED = ROOT / "results/baf_corrected"
RB = ROOT / "results/rebuttal_2026/f0_ablation"
OUT = RB / "reviewer_response"
DERIVED = ROOT / "packaging/aamas_revision/derived"
MANUSCRIPT = ROOT / "AAMAS-manuscript.tex"
REG = [(0.05, 0.0114), (0.05, 0.057), (0.05, 0.285), (0.15, 0.0114), (0.15, 0.057), (0.15, 0.285)]
POLICY = {"A": ("main", "DeCCaF", "DeCCaF"), "C": ("ablation", "Only-Def", "F1-only"),
          "E": ("main", "FairDefer-0.02", "Full FairDefer (eps_EO=.02)")}
METRICS = ("delta_eo", "delta_def", "cost_per100")
PLANNED = 25
SENT_L, SENT_R = "«", "»"


# --------------------------------------------------------------------------- loading
def load_policy_trials():
    rows = []
    for label, (exp, suffix, _) in POLICY.items():
        for p in sorted((SEALED / "raw" / exp).glob(f"*_age_balanced_n1000_{suffix}/trial.csv")):
            t = pd.read_csv(p)
            t["policy"] = label
            t["source_file"] = str(p.relative_to(SEALED))
            rows.append(t)
    return pd.concat(rows, ignore_index=True)


def t_ci(d):
    d = np.asarray(d, float)
    d = d[np.isfinite(d)]
    n = len(d)
    if n < 2:
        return (float(d.mean()) if n else np.nan), np.nan, np.nan, n
    m, h = d.mean(), stats.t.ppf(0.975, n - 1) * stats.sem(d)
    return float(m), float(m - h), float(m + h), n


def level_and_paired(tr):
    levels, pairs = [], []
    for ar, lam in REG:
        reg = tr[(tr.alert_rate == ar) & (tr["lambda"] == lam)]
        piv = {k: reg[reg.policy == k].set_index("trial") for k in "ACE"}
        for k in "ACE":
            d = piv[k]
            ok = d[d.complete.astype(bool)]
            for m in METRICS:
                mean, lo, hi, n = t_ci(ok[m])
                levels.append({"alert_rate": ar, "lambda": lam, "policy": k, "metric": m, "n_valid": n,
                               "n_planned": PLANNED, "mean": mean, "ci95_lo": lo, "ci95_hi": hi})
        for treat, ref in (("C", "A"), ("E", "A"), ("E", "C")):
            ct = piv[treat][piv[treat].complete.astype(bool)]
            cr = piv[ref][piv[ref].complete.astype(bool)]
            common = ct.index.intersection(cr.index)
            for m in METRICS:
                mean, lo, hi, n = t_ci(ct.loc[common, m].to_numpy(float) - cr.loc[common, m].to_numpy(float))
                pairs.append({"alert_rate": ar, "lambda": lam, "comparison": f"{treat}-{ref}", "metric": m,
                              "n_pairs": n, "n_planned": PLANNED, "mean_diff": mean, "ci95_lo": lo, "ci95_hi": hi,
                              "ci_excludes_zero": bool(np.isfinite(lo) and (lo > 0 or hi < 0)),
                              "mean_ref": float(cr.loc[common, m].mean())})
    return pd.DataFrame(levels), pd.DataFrame(pairs)


# --------------------------------------------------------------------------- registry
class Registry(dict):
    def put(self, key, text, source, manuscript_token=None, note=""):
        self[key] = {"text": str(text), "source": source, "manuscript_token": manuscript_token, "note": note}


def f4(x):
    return f"{x:.4f}"


def f3(x):
    return f"{x:.3f}"


def ci_text(m, lo, hi, nd=4):
    return f"{m:.{nd}f} [{lo:.{nd}f}, {hi:.{nd}f}]"


def build_registry(levels, pairs, fv, solver, verdict, tr):
    R = Registry()
    P = lambda comp, metric: pairs[(pairs.comparison == comp) & (pairs.metric == metric)]  # noqa: E731
    src_trials = "sealed raw/main + raw/ablation trial.csv"
    # ---- E-C EO classification (original 25-trial denominators)
    ec = P("E-C", "delta_eo").reset_index(drop=True)
    sig = ec[ec.ci_excludes_zero]
    inc = ec[~ec.ci_excludes_zero]
    R.put("n_sig", len(sig), src_trials)
    R.put("n_inc", len(inc), src_trials)
    R.put("sig_regimes", "; ".join(f"ar={r.alert_rate}, lambda={r['lambda']}" for _, r in sig.iterrows()), src_trials)
    R.put("inc_regimes", "; ".join(f"ar={r.alert_rate}, lambda={r['lambda']}" for _, r in inc.iterrows()), src_trials)
    R.put("ec_eo_sig_min", f4(-sig.mean_diff.max()), src_trials)
    R.put("ec_eo_sig_max", f4(-sig.mean_diff.min()), src_trials)
    rel = (-sig.mean_diff / sig.mean_ref * 100)
    R.put("ec_eo_sig_rel_min", f"{rel.min():.1f}", src_trials)
    R.put("ec_eo_sig_rel_max", f"{rel.max():.1f}", src_trials)
    for _, r in ec.iterrows():
        k = f"ec_eo_{r.alert_rate}_{r['lambda']}"
        R.put(k, ci_text(r.mean_diff, r.ci95_lo, r.ci95_hi), src_trials, note=f"n={r.n_pairs}")
    # ---- E-C cost
    cc = P("E-C", "cost_per100").reset_index(drop=True)
    R.put("ec_cost_min", f"{cc.mean_diff.min():+.3f}", src_trials)
    R.put("ec_cost_max", f"{cc.mean_diff.max():+.3f}", src_trials)
    relc = cc.mean_diff / cc.mean_ref * 100
    R.put("ec_cost_rel_max", f"{relc.max():.2f}", src_trials)
    R.put("ec_cost_n_sig", int(cc.ci_excludes_zero.sum()), src_trials)
    hi_cost = cc.loc[cc.mean_diff.idxmax()]
    R.put("ec_cost_max_regime", f"ar={hi_cost.alert_rate}, lambda={hi_cost['lambda']}", src_trials)
    R.put("ec_cost_max_ci", ci_text(hi_cost.mean_diff, hi_cost.ci95_lo, hi_cost.ci95_hi, 3), src_trials)
    # ---- E-A (manuscript's headline comparison)
    ea = P("E-A", "delta_eo")
    R.put("ea_eo_n_sig", int(ea.ci_excludes_zero.sum()), src_trials)
    R.put("ea_def_n_sig", int(P("E-A", "delta_def").ci_excludes_zero.sum()), src_trials)
    eacost = P("E-A", "cost_per100")
    R.put("ea_cost_min", f"{eacost.mean_diff.min():+.4f}", src_trials, manuscript_token="-0.0084")
    R.put("ea_cost_max", f"{eacost.mean_diff.max():+.4f}", src_trials, manuscript_token="+0.0301")
    slack = tr[tr.policy.isin(["C", "E"])][["slack_eo", "slack_def", "slack_cost"]].astype(float)
    R.put("slack_max", f"{np.nanmax(slack.to_numpy()):.4g}", src_trials)
    # ---- C-A, E-C deferral
    R.put("ca_def_n_sig", int(P("C-A", "delta_def").ci_excludes_zero.sum()), src_trials)
    R.put("ca_eo_n_sig", int(P("C-A", "delta_eo").ci_excludes_zero.sum()), src_trials)
    R.put("ec_def_n_sig", int(P("E-C", "delta_def").ci_excludes_zero.sum()), src_trials)
    R.put("ec_def_absmax", f4(P("E-C", "delta_def").mean_diff.abs().max()), src_trials)
    ca = P("C-A", "delta_eo").set_index(["alert_rate", "lambda"]).mean_diff
    ea_i = ea.set_index(["alert_rate", "lambda"]).mean_diff
    for (ar, lam), v in ca.items():
        R.put(f"ca_eo_{ar}_{lam}", ci_text(v, *P('C-A', 'delta_eo').set_index(['alert_rate', 'lambda']).loc[(ar, lam), ['ci95_lo', 'ci95_hi']]), src_trials)
        R.put(f"f1share_{ar}_{lam}", f"{100 * v / ea_i[(ar, lam)]:.0f}" if ea_i[(ar, lam)] < -0.002 else "NA", src_trials,
              note="ratio of means C-A over E-A; descriptive, no interval")
    # ---- final verification (post hoc sensitivity)
    f14 = fv[(fv.alert_rate == 0.05) & (fv["lambda"] == 0.285) & (fv.metric == "delta_eo") & (fv.analysis_set.str.startswith("excl."))]
    r0, r1 = f14[f14.solver_filter == "none"].iloc[0], f14[f14.solver_filter == "OPTIMAL-only"].iloc[0]
    R.put("x14_n", int(r0.n_pairs), "final_verification table")
    R.put("x14_eo", ci_text(r0.mean_E_minus_C, r0.ci95_lo, r0.ci95_hi), "final_verification table")
    R.put("x14opt_n", int(r1.n_pairs), "final_verification table")
    R.put("x14opt_eo", ci_text(r1.mean_E_minus_C, r1.ci95_lo, r1.ci95_hi), "final_verification table")
    opt = fv[(fv.metric == "delta_eo") & (fv.solver_filter == "OPTIMAL-only") & ~fv.analysis_set.str.contains("incl")]
    R.put("opt_n_sig", int(opt.ci_excludes_zero.sum()), "final_verification table")
    R.put("opt_n_min", int(opt.n_pairs.min()), "final_verification table")
    R.put("opt_n_max", int(opt.n_pairs.max()), "final_verification table")
    optc = fv[(fv.metric == "cost_per100") & (fv.solver_filter == "OPTIMAL-only") & ~fv.analysis_set.str.contains("incl")]
    R.put("opt_cost_n_sig", int(optc.ci_excludes_zero.sum()), "final_verification table")
    # ---- F2 redundancy
    R.put("f2_batches", verdict["paired_batch_rows_checked"] // 2, "f2_redundancy_verdict.json")
    R.put("f2_implied", verdict["paired_batch_rows_checked"] // 2 - len({(b["alert_rate"], b["lambda"], b["trial"], b["batch"]) for b in verdict["not_implied_batches"]}), "f2_redundancy_verdict.json")
    nt = sorted({b["trial"] for b in verdict["not_implied_batches"]})
    assert len(nt) == 1, nt
    R.put("x14_trial", int(nt[0]), "f2_redundancy_verdict.json")
    assert fv.analysis_set.str.contains(f"excl. trial {nt[0]}").any(), "final_verification exclusion does not match audit"
    R.put("f2_viol", verdict["f2_violations_in_any_saved_solution"], "f2_redundancy_verdict.json")
    # ---- solver evidence
    s = solver
    R.put("solves_total", f"{len(s):,}", "solver_batches_recomputed.csv", manuscript_token="22,770")
    for st, tok in (("OPTIMAL", "22,570"), ("FEASIBLE", "186"), ("UNKNOWN", "14"), ("INFEASIBLE", None)):
        n = int((s.solver_status == st).sum())
        R.put(f"solves_{st}", f"{n:,}", "solver_batches_recomputed.csv", manuscript_token=tok if n else None)
    scal = s[s.experiment == "scalability"]
    R.put("scal_total", len(scal), "solver_batches_recomputed.csv", manuscript_token="500")
    R.put("scal_opt", int((scal.solver_status == "OPTIMAL").sum()), "solver_batches_recomputed.csv", manuscript_token="459")
    R.put("scal_feas", int((scal.solver_status == "FEASIBLE").sum()), "solver_batches_recomputed.csv", manuscript_token="41")
    rt = {}
    for name, (exp, method) in {"deccaf": ("main", "DeCCaF"), "e": ("main", "FairDefer-0.02"), "c": ("ablation", "Only Def"),
                                "deccaf_abl": ("ablation", "DeCCaF")}.items():
        d = s[(s.experiment == exp) & (s.method == method) & (s.batch_size == 1000)]
        rt[name] = d
        R.put(f"rt_med_{name}", f"{d.solver_runtime.median():.1f}", "solver_batches_recomputed.csv")
        R.put(f"rt_p90_{name}", f"{d.solver_runtime.quantile(0.9):.1f}", "solver_batches_recomputed.csv")
        R.put(f"nonopt_{name}", int((d.solver_status != "OPTIMAL").sum()), "solver_batches_recomputed.csv")
        R.put(f"n_{name}", f"{len(d):,}", "solver_batches_recomputed.csv")
    R.put("unknown_focal", int(((s.solver_status == "UNKNOWN") & s.method.isin(["DeCCaF", "Only Def", "FairDefer-0.02"])).sum()), "solver_batches_recomputed.csv")
    R.put("unknown_methods", ", ".join(sorted(s[s.solver_status == "UNKNOWN"].method.unique())), "solver_batches_recomputed.csv")
    feas = s[s.solver_status == "FEASIBLE"]
    R.put("feas_gap_med", f"{feas.optimality_gap.median():.4f}", "solver_batches_recomputed.csv")
    R.put("feas_gap_max", f"{feas.optimality_gap.max():.3f}", "solver_batches_recomputed.csv")
    R.put("feas_gap_p90", f"{feas.optimality_gap.quantile(0.9):.4f}", "solver_batches_recomputed.csv")
    opt_gap = s[s.solver_status == "OPTIMAL"].optimality_gap
    R.put("opt_gap_max", f"{opt_gap.max():g}", "solver_batches_recomputed.csv")
    # ---- capacity (post-hoc derived diagnostics shipped with the packaging)
    pooled = pd.read_csv(DERIVED / "capacity_utilisation/capacity_summary_pooled.csv").iloc[0]
    byreg = pd.read_csv(DERIVED / "capacity_utilisation/capacity_summary_by_regime.csv")
    dec = byreg[byreg.method == "DeCCaF"]
    R.put("cap_any", f"{100 * pooled.frac_batches_any_at_capacity:.1f}", "derived/capacity_utilisation/capacity_summary_pooled.csv")
    R.put("cap_util_med", f"{pooled.total_util_median:.2f}", "derived/capacity_utilisation/capacity_summary_pooled.csv")
    R.put("cap_exp_at", f"{100 * pooled.frac_experts_at_cap_mean:.0f}", "derived/capacity_utilisation/capacity_summary_pooled.csv")
    R.put("cap_util_reg_min", f"{dec.total_util_median.min():.2f}", "derived/capacity_utilisation/capacity_summary_by_regime.csv")
    R.put("cap_util_reg_max", f"{dec.total_util_median.max():.2f}", "derived/capacity_utilisation/capacity_summary_by_regime.csv")
    # ---- global vs pointwise (DeCCaF - OvA realised cost, post hoc)
    gp = pd.read_csv(DERIVED / "global_vs_pointwise/paired_summary.csv")
    R.put("gp_n_sig", int(gp.ci_excludes_zero.sum()), "derived/global_vs_pointwise/paired_summary.csv")
    R.put("gp_min", f"{gp.mean_diff.min():.3f}", "derived/global_vs_pointwise/paired_summary.csv")
    R.put("gp_max", f"{gp.mean_diff.max():.3f}", "derived/global_vs_pointwise/paired_summary.csv")
    # ---- additional registry entries for the corrected reviewer mapping
    import yaml
    cfg = yaml.safe_load((ROOT / "configs/manuscript.yaml").read_text())
    pg = cfg["pareto"]
    R.put("pareto_evals", f"{(1 + len(pg['deferral']) * len(pg['cost']) * len(pg['concentration'])) * len(cfg['alert_rates']) * len(cfg['lambdas']) * cfg['trials']:,}",
          "configs/manuscript.yaml (planned grid, not run)")
    # EO reliability (manuscript section 'Expected EO is not a reliable batch-level predictor')
    src = pd.read_csv(DERIVED / "eo_fairdefer_source.csv")
    fd = src[(src.included.astype(str) == "True") & src.method.isin(["FairDefer-0.02", "FairDefer-0.05"])]
    pear, spear = [], []
    for _, g in fd.groupby(["method", "alert_rate", "lambda"]):
        pear.append(stats.pearsonr(g.expected_eo, g.realised_eo).statistic)
        spear.append(stats.spearmanr(g.expected_eo, g.realised_eo).statistic)
    R.put("eo_records", f"{len(fd):,}", "derived/eo_fairdefer_source.csv", manuscript_token="2,554")
    R.put("eo_strata", len(pear), "derived/eo_fairdefer_source.csv")
    R.put("eo_pear_min", f"{min(pear):.4f}", "derived/eo_fairdefer_source.csv", manuscript_token="-0.1544")
    R.put("eo_pear_max", f"{max(pear):.4f}", "derived/eo_fairdefer_source.csv", manuscript_token="0.0908")
    R.put("eo_spear_min", f"{min(spear):.4f}", "derived/eo_fairdefer_source.csv", manuscript_token="-0.1892")
    R.put("eo_spear_max", f"{max(spear):.4f}", "derived/eo_fairdefer_source.csv", manuscript_token="0.1774")
    summ = json.loads((DERIVED / "summary.json").read_text())
    R.put("eo_all_eligible", f"{summ['eo']['all_eligible']:,}", "derived/summary.json", manuscript_token="10,216")
    # epsilon_EO = .02 vs .05 versus DeCCaF (point estimates per regime)
    t05 = []
    for p_ in sorted((SEALED / "raw/main").glob("*_age_balanced_n1000_FairDefer-0.05/trial.csv")):
        t05.append(pd.read_csv(p_))
    t05 = pd.concat(t05, ignore_index=True)
    lower02 = 0
    for ar, lam in REG:
        m05 = t05[(t05.alert_rate == ar) & (t05["lambda"] == lam)].set_index("trial").delta_eo
        a_ = tr[(tr.policy == "A") & (tr.alert_rate == ar) & (tr["lambda"] == lam)].set_index("trial").delta_eo
        e_ = tr[(tr.policy == "E") & (tr.alert_rate == ar) & (tr["lambda"] == lam)].set_index("trial").delta_eo
        d05, d02 = (m05 - a_).mean(), (e_ - a_).mean()
        lower02 += int(d02 < d05)
        R.put(f"eps05_ea_{ar}_{lam}", f"{d05:.4f}", src_trials + " (+ FairDefer-0.05)")
    R.put("eps02_lower_n", lower02, src_trials + " (+ FairDefer-0.05)")
    # absolute levels and deferral rates
    for k, nm in (("A", "deccaf"), ("E", "full")):
        lv_eo = levels[(levels.policy == k) & (levels.metric == "delta_eo")]["mean"]
        R.put(f"abs_eo_{nm}_min", f4(lv_eo.min()), src_trials)
        R.put(f"abs_eo_{nm}_max", f4(lv_eo.max()), src_trials)
        dr = tr[(tr.policy == k) & tr.complete.astype(bool)].groupby(["alert_rate", "lambda"]).deferral_rate.mean()
        R.put(f"defrate_{nm}_min", f"{100 * dr.min():.1f}", src_trials)
        R.put(f"defrate_{nm}_max", f"{100 * dr.max():.1f}", src_trials)
    # capacity budget
    f2b = pd.read_csv(RB / "f2_redundancy_audit/f2_redundancy_batches.csv")
    full_b = f2b[f2b.n_cases == 1000]
    assert full_b.sum_capacity.nunique() == 1
    R.put("budget_1000", int(full_b.sum_capacity.iloc[0]), "f2_redundancy_batches.csv (saved capacities)")
    R.put("budget_pct", f"{100 * full_b.sum_capacity.iloc[0] / 1000:.1f}", "f2_redundancy_batches.csv (saved capacities)")
    R.put("n_experts", cfg["experts"], "configs/manuscript.yaml")
    # time limit and scalability
    lim = int((s.solver_runtime >= 299).sum())
    R.put("n_atlimit", lim, "solver_batches_recomputed.csv")
    R.put("pct_atlimit", f"{100 * lim / len(s):.2f}", "solver_batches_recomputed.csv")
    sc = s[s.experiment == "scalability"]
    cell = sc.groupby(["batch_size", "experts"]).solver_runtime.median()
    R.put("scal_50_50_med", f"{cell[(50, 50)]:.1f}", "solver_batches_recomputed.csv", manuscript_token="300\\,s limit at the median")
    R.put("scal_1000_50_med", f"{cell[(1000, 50)]:.3f}", "solver_batches_recomputed.csv", manuscript_token="123.448")
    R.put("scal_50_50_nonopt", int(((sc.batch_size == 50) & (sc.experts == 50) & (sc.solver_status != "OPTIMAL")).sum()), "solver_batches_recomputed.csv")
    R.put("scal_1000_50_nonopt", int(((sc.batch_size == 1000) & (sc.experts == 50) & (sc.solver_status != "OPTIMAL")).sum()), "solver_batches_recomputed.csv")
    R.put("n_experts_big", int(sc.experts.max()), "solver_batches_recomputed.csv")
    R.put("scal_small_n", int(sc.batch_size.min()), "solver_batches_recomputed.csv")
    R.put("scal_large_n", int(sc.batch_size.max()), "solver_batches_recomputed.csv")
    assert (sc.experts.max(), sc.batch_size.min(), sc.batch_size.max()) == (50, 50, 1000)
    R.put("scal_cells", len(cell), "solver_batches_recomputed.csv")
    R.put("scal_cells_all_opt", int((sc.groupby(["batch_size", "experts"]).solver_status.apply(lambda x: (x == "OPTIMAL").all())).sum()), "solver_batches_recomputed.csv")
    mx = s[(s.experiment == "main") & (s.method == "FairDefer-0.02")].solver_runtime.max()
    R.put("e_rt_max", f"{mx:.1f}", "solver_batches_recomputed.csv")
    return R


def render(template, R, used):
    def sub(m):
        k = m.group(1)
        if k not in R:
            raise KeyError(f"unresolved placeholder {k}")
        used.add(k)
        return f"{SENT_L}{R[k]['text']}{SENT_R}"
    return re.sub(r"\{\{(\w[\w.\-]*)\}\}", sub, template)


ALLOWED_CONSTANTS = {"0.7", "0.02", "0.05", "300", "10000", "25", "6", "1", "2", "3", "4", "5", "7", "2026", "2027", "24", "1000", "50",
                     "0", "F0", "F1", "F2", "F3", "C1", "C2", "W1", "W7", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "BAF", "E", "A", "C", "20260924",
                     "0.0114", "0.057", "0.285", "0.15", "02", "05", "6397", "100", "90", "95", "8", "Ln1K", "d4vh", "8hAz", "T2", "T2-A", "T2-B", "50"}


def scan_numbers(rendered):
    """Numeric tokens in prose outside registry-inserted spans."""
    prose = re.sub(f"{SENT_L}.*?{SENT_R}", " ", rendered, flags=re.S)
    prose = re.sub(r"`[^`]*`", " ", prose)           # code spans (regime labels, file names)
    prose = re.sub(r"\|[^\n]*\|", " ", prose)           # generated tables are rendered from CSVs
    toks = re.findall(r"(?<![A-Za-z_])\d[\d,]*\.?\d*", prose)
    return sorted({t.rstrip(".,") for t in toks} - ALLOWED_CONSTANTS)


# --------------------------------------------------------------------------- documents
def evidence_table(levels, pairs, fv, solver_summary, extra):
    a = levels.assign(block="regime_level_mean_original_25_trials")
    b = pairs.assign(block="paired_difference_original_25_trials")
    f = fv.assign(block="post_hoc_sensitivity_E_minus_C")
    parts = [a.rename(columns={"policy": "policy_or_comparison", "mean": "value", "ci95_lo": "ci_lo", "ci95_hi": "ci_hi"})
             [["block", "alert_rate", "lambda", "policy_or_comparison", "metric", "n_valid", "n_planned", "value", "ci_lo", "ci_hi"]]]
    b2 = b.rename(columns={"comparison": "policy_or_comparison", "mean_diff": "value", "ci95_lo": "ci_lo", "ci95_hi": "ci_hi", "n_pairs": "n_valid"})
    b2["ci_excludes_zero"] = b.ci_excludes_zero
    parts.append(b2[["block", "alert_rate", "lambda", "policy_or_comparison", "metric", "n_valid", "n_planned", "value", "ci_lo", "ci_hi", "ci_excludes_zero"]])
    f2 = f.rename(columns={"mean_E_minus_C": "value", "ci95_lo": "ci_lo", "ci95_hi": "ci_hi", "n_pairs": "n_valid", "planned_pairs": "n_planned"})
    f2["policy_or_comparison"] = "E-C | " + f.analysis_set + " | " + f.solver_filter
    parts.append(f2[["block", "alert_rate", "lambda", "policy_or_comparison", "metric", "n_valid", "n_planned", "value", "ci_lo", "ci_hi", "ci_excludes_zero"]])
    table = pd.concat(parts, ignore_index=True)
    return pd.concat([table, extra], ignore_index=True)


def md_table(levels, pairs, fv):
    L = ["| ar | lambda | DeCCaF EO / def / cost | F1-only EO / def / cost | Full EO / def / cost | n | Full - F1-only EO diff [95% CI] | Full - F1-only cost diff [95% CI] | class |",
         "|---|---|---|---|---|---|---|---|---|"]
    for ar, lam in REG:
        def cell(k):
            v = [levels[(levels.alert_rate == ar) & (levels["lambda"] == lam) & (levels.policy == k) & (levels.metric == m)].iloc[0] for m in METRICS]
            return f"{v[0]['mean']:.4f} / {v[1]['mean']:.4f} / {v[2]['mean']:.3f}", int(v[0].n_valid)
        (ca, na), (cc, nc), (ce, ne) = cell("A"), cell("C"), cell("E")
        e = pairs[(pairs.alert_rate == ar) & (pairs["lambda"] == lam) & (pairs.comparison == "E-C") & (pairs.metric == "delta_eo")].iloc[0]
        c = pairs[(pairs.alert_rate == ar) & (pairs["lambda"] == lam) & (pairs.comparison == "E-C") & (pairs.metric == "cost_per100")].iloc[0]
        cls = "CI excludes 0" if e.ci_excludes_zero else "inconclusive"
        L.append(f"| {ar} | {lam} | {ca} | {cc} | {ce} | {min(na, nc, ne)}/{PLANNED} | {ci_text(e.mean_diff, e.ci95_lo, e.ci95_hi)} | "
                 f"{ci_text(c.mean_diff, c.ci95_lo, c.ci95_hi, 3)} | {cls} |")
    return "\n".join(L)


def md_sens_table(fv):
    L = ["| ar | lambda | original (all pairs) EO Full - F1-only | n | post hoc: excl. trial 14 where F2 not implied | n | post hoc: OPTIMAL-only trials | n |", "|---|---|---|---|---|---|---|---|"]
    d = fv[fv.metric == "delta_eo"]
    for ar, lam in REG:
        s = d[(d.alert_rate == ar) & (d["lambda"] == lam)]
        if (ar, lam) == (0.05, 0.285):
            orig = s[s.analysis_set.str.contains("incl") & (s.solver_filter == "none")].iloc[0]
            ex = s[s.analysis_set.str.startswith("excl.") & (s.solver_filter == "none")].iloc[0]
            op = s[s.analysis_set.str.startswith("excl.") & (s.solver_filter == "OPTIMAL-only")].iloc[0]
            optlabel = " (also excl. trial 14)"
        else:
            orig = s[s.solver_filter == "none"].iloc[0]
            ex = orig
            op = s[s.solver_filter == "OPTIMAL-only"].iloc[0]
            optlabel = ""
        L.append(f"| {ar} | {lam} | {ci_text(orig.mean_E_minus_C, orig.ci95_lo, orig.ci95_hi)} | {orig.n_pairs} | "
                 f"{'not needed (F2 implied in all batches)' if ex is orig else ci_text(ex.mean_E_minus_C, ex.ci95_lo, ex.ci95_hi)} | "
                 f"{'-' if ex is orig else ex.n_pairs} | {ci_text(op.mean_E_minus_C, op.ci95_lo, op.ci95_hi)}{optlabel} | {op.n_pairs} |")
    return "\n".join(L)


RESPONSE = open(Path(__file__).with_name("rebuttal_reviewer_response_template.md")).read() if Path(__file__).with_name("rebuttal_reviewer_response_template.md").exists() else ""
LIMITS = open(Path(__file__).with_name("rebuttal_limitations_template.md")).read() if Path(__file__).with_name("rebuttal_limitations_template.md").exists() else ""


def manuscript_checks(levels, pairs, R):
    """Compare recomputed numbers with tokens printed in the submitted manuscript (read-only)."""
    text = MANUSCRIPT.read_text()
    rows = []
    # Table: fairness_summary, eps_EO=.02 columns (E-A vs DeCCaF), EO and deferral
    for ar, lam in REG:
        for m, label in (("delta_eo", "EO"), ("delta_def", "deferral")):
            r = pairs[(pairs.alert_rate == ar) & (pairs["lambda"] == lam) & (pairs.comparison == "E-A") & (pairs.metric == m)].iloc[0]
            token = f"{r.mean_diff:.4f}\\ [{r.ci95_lo:.4f},\\ {r.ci95_hi:.4f}]"
            rows.append({"claim": f"E-A {label} diff, ar={ar}, lambda={lam}", "recomputed": token, "in_manuscript": token in text,
                         "n": int(r.n_pairs)})
    for ar, lam in REG:
        v = R[f"eps05_ea_{ar}_{lam}"]["text"]
        rows.append({"claim": f"FairDefer-.05 minus DeCCaF EO mean, ar={ar}, lambda={lam}", "recomputed": v,
                     "in_manuscript": (v + "\\ [") in text, "n": 25})
    for ar, lam in REG:
        for k, name in (("A", "DeCCaF"), ("E", "FairDefer-.02")):
            r = levels[(levels.alert_rate == ar) & (levels["lambda"] == lam) & (levels.policy == k) & (levels.metric == "cost_per100")].iloc[0]
            half = (r.ci95_hi - r.ci95_lo) / 2
            token = f"{r['mean']:.4f} \\pm {half:.4f}"
            rows.append({"claim": f"{name} cost/100 mean +- CI, ar={ar}, lambda={lam}", "recomputed": token,
                         "in_manuscript": token in text, "n": int(r.n_valid)})
    for key, v in R.items():
        if v["manuscript_token"]:
            tok = v["manuscript_token"].replace("+", "")
            ok = tok in text or v["manuscript_token"] in text
            rows.append({"claim": f"registry:{key}", "recomputed": v["text"], "in_manuscript": ok, "n": ""})
    return pd.DataFrame(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tr = load_policy_trials()
    levels, pairs = level_and_paired(tr)
    fv = pd.read_csv(RB / "final_verification/f0_final_verification_table.csv")
    solver = pd.read_csv(OUT / "solver_batches_recomputed.csv")
    verdict = json.loads((RB / "f2_redundancy_audit/f2_redundancy_verdict.json").read_text())
    R = build_registry(levels, pairs, fv, solver, verdict, tr)

    # tables whose text is embedded verbatim
    tables = {"TABLE_MAIN": md_table(levels, pairs, fv), "TABLE_SENS": md_sens_table(fv)}

    # solver evidence table rows (long form) for the CSV
    solver_rows = []
    for exp, g in solver.groupby("experiment"):
        solver_rows.append({"block": "solver_status_by_experiment", "policy_or_comparison": exp, "metric": "n_solves", "value": len(g)})
        for st in ("OPTIMAL", "FEASIBLE", "UNKNOWN", "INFEASIBLE"):
            solver_rows.append({"block": "solver_status_by_experiment", "policy_or_comparison": exp, "metric": f"n_{st}", "value": int((g.solver_status == st).sum())})
        solver_rows.append({"block": "solver_runtime_by_experiment", "policy_or_comparison": exp, "metric": "median_s", "value": float(g.solver_runtime.median())})
        solver_rows.append({"block": "solver_runtime_by_experiment", "policy_or_comparison": exp, "metric": "p90_s", "value": float(g.solver_runtime.quantile(.9))})
    for (exp, meth), g in solver[solver.experiment.isin(["main", "ablation"]) & (solver.batch_size == 1000)].groupby(["experiment", "method"]):
        solver_rows.append({"block": "solver_runtime_by_method_n1000", "policy_or_comparison": f"{exp}/{meth}", "metric": "median_s", "value": float(g.solver_runtime.median()), "n_valid": len(g)})
        solver_rows.append({"block": "solver_runtime_by_method_n1000", "policy_or_comparison": f"{exp}/{meth}", "metric": "n_nonOPTIMAL", "value": int((g.solver_status != "OPTIMAL").sum()), "n_valid": len(g)})
    extra = pd.DataFrame(solver_rows)
    evidence_table(levels, pairs, fv, None, extra).to_csv(OUT / "reviewer_evidence_table.csv", index=False)

    used = set()
    tpl = (Path(__file__).with_name("rebuttal_reviewer_response_template.md")).read_text()
    for k, v in tables.items():
        tpl = tpl.replace("{{" + k + "}}", v)
    rendered = render(tpl, R, used)
    problems = scan_numbers(rendered)
    clean = rendered.replace(SENT_L, "").replace(SENT_R, "")
    (OUT / "reviewer_response_draft.md").write_text(clean)

    lim_tpl = (Path(__file__).with_name("rebuttal_limitations_template.md")).read_text()
    lim = render(lim_tpl, R, used)
    problems += [f"limitations:{t}" for t in scan_numbers(lim)]
    (OUT / "remaining_limitations.md").write_text(lim.replace(SENT_L, "").replace(SENT_R, ""))

    claims = pd.DataFrame([{"key": k, "value": v["text"], "source": v["source"], "note": v["note"],
                            "used_in_draft": k in used} for k, v in R.items()])
    claims.to_csv(OUT / "evidence_claims.csv", index=False)
    mc = manuscript_checks(levels, pairs, R)
    mc.to_csv(OUT / "manuscript_crosscheck.csv", index=False)

    V = ["# Evidence verification", "",
         "Generated by `scripts/rebuttal_reviewer_response.py` from saved evidence only (no CP-SAT, no sealed writes).", "",
         "## 1. Every number in the draft is registry-derived", "",
         f"- Registry entries: {len(R)}; used in draft/limitations: {len(used)}; each has a source in `evidence_claims.csv`.",
         f"- Numeric tokens in prose not produced by the registry and not on the fixed-constant allow-list "
         f"(design constants such as 0.7, 0.02, 300 s, 25 trials, regime labels): **{len(problems)}** {problems if problems else ''}", "",
         "## 2. Cross-check against the submitted manuscript (read-only)", "",
         f"- Tokens checked: {len(mc)}; present verbatim in `AAMAS-manuscript.tex`: **{int(mc.in_manuscript.sum())}**; absent: **{int((~mc.in_manuscript).sum())}**.", ""]
    if (~mc.in_manuscript).any():
        V += ["| claim | recomputed | note |", "|---|---|---|"]
        for _, r in mc[~mc.in_manuscript].iterrows():
            V.append(f"| {r.claim} | {r.recomputed} | not found verbatim |")
        V.append("")
    V += ["Rounding caveat: the manuscript prints means/intervals at 4 decimals; the check requires an exact string match, so a "
          "mismatch would flag either a data difference or a formatting difference to be inspected, not both silently.", "",
          "## 3. Items that are NOT in the manuscript (new post-hoc derived values)", "",
          "E-C (F1-only vs Full) contrasts, the trial-14 exclusion, OPTIMAL-only sensitivity, F2 structural-redundancy counts, and per-method "
          "runtime summaries are new post-hoc analyses (committed `eb58b29e`, `b5b8c8a8`, and this package). The F1-only arm is the sealed "
          "ablation `Only Def`; E is sealed `FairDefer-0.02`. These comparisons were not pre-specified.", "",
          "## 4. Source integrity", ""]
    anchors = {n: digest(SEALED / n) for n in ("frozen.json", "manifest.json", "study_status.json")}
    V += [f"- sha256 `{n}`: `{h}`" for n, h in anchors.items()]
    V += [f"- manuscript sha256: `{digest(MANUSCRIPT)}` (not modified)", f"- configs/manuscript.yaml sha256: `{digest(ROOT / 'configs/manuscript.yaml')}`", "",
          "## 5. Recomputed headline numbers", ""]
    for k in ("solves_total", "solves_OPTIMAL", "solves_FEASIBLE", "solves_UNKNOWN", "solves_INFEASIBLE", "scal_total", "scal_opt", "scal_feas",
              "n_sig", "n_inc", "f2_batches", "f2_implied", "cap_any", "cap_util_med"):
        V.append(f"- `{k}` = {R[k]['text']}  (source: {R[k]['source']})")
    # ---- reviewer-mapping structure check
    draft = clean
    needed = [f"**W{i} (" for i in range(1, 8)] + [f"## Reviewer {r}" for r in ("8hAz", "6397", "d4vh", "Ln1K")]
    missing = [n for n in needed if n not in draft]
    tags = {t: draft.count(f"[{t}") for t in ("DONE-sealed", "DONE-post hoc", "TEXT", "OPEN", "PENDING-T2")}
    t2 = draft.split("<!-- T2-INTEGRATION-START -->")[1].split("<!-- T2-INTEGRATION-END -->")[0] if "<!-- T2-INTEGRATION-START -->" in draft else None
    V += ["", "## 6. Reviewer-mapping structure", "",
          f"- Required headings (W1-W7 of 8hAz; sections for 8hAz, 6397, d4vh, Ln1K) missing: **{missing if missing else 'none'}**.",
          f"- Remaining `W?` placeholders: **{draft.count('W?')}**.",
          f"- Status-tag counts: {tags}.",
          f"- Terminal 2 placeholder block present: **{t2 is not None}**; digits outside reviewer/section ids, W-codes and code spans: "
          f"**{None if t2 is None else re.findall(r'[0-9]', re.sub(r'6397|8hAz|d4vh|Ln1K|T2-[AB]|W[0-9]|`[^`]*`|Terminal 2', '', t2))}** (must be empty).",
          "- No external fairness-aware baseline, tighter-capacity run, expert-misspecification run or alternative-solver run is reported; "
          "the draft marks each as OPEN."]
    (OUT / "evidence_verification.md").write_text("\n".join(V) + "\n")
    json.dump({"scan_problems": problems, "manuscript_missing": mc[~mc.in_manuscript].claim.tolist(),
               "used_keys": sorted(used)}, open(OUT / "verification_summary.json", "w"), indent=1)
    print("problems:", problems)
    print("manuscript tokens:", len(mc), "missing:", int((~mc.in_manuscript).sum()))
    print(mc[~mc.in_manuscript].to_string())


if __name__ == "__main__":
    main()
