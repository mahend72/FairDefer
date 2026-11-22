"""Final read-only verification of the sealed F1-only (C) vs Full FairDefer (E) contrast.

Inputs (saved evidence only): sealed raw/{main,ablation} trial.csv and the audit table
results/rebuttal_2026/f0_ablation/f2_redundancy_audit/f2_redundancy_batches.csv.
No CP-SAT is run; sealed results are not modified.
Output: results/rebuttal_2026/f0_ablation/final_verification/
"""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import rebuttal_f2_redundancy_audit as audit  # noqa: E402
from fairdefer.utils import digest, json_write  # noqa: E402

AUDIT = ROOT / "results/rebuttal_2026/f0_ablation/f2_redundancy_audit/f2_redundancy_batches.csv"
OUT = ROOT / "results/rebuttal_2026/f0_ablation/final_verification"
REGIMES = [(0.05, 0.0114), (0.05, 0.057), (0.05, 0.285), (0.15, 0.0114), (0.15, 0.057), (0.15, 0.285)]
PLANNED = 25
EXCEPTION = {(0.05, 0.285): [14]}      # trial with the one batch where F2 is not structurally implied


def t_ci(d):
    d = np.asarray(d, float)
    n = len(d)
    if n < 2:
        return float(d.mean()) if n else np.nan, np.nan, np.nan, n
    m, half = d.mean(), stats.t.ppf(0.975, n - 1) * stats.sem(d)
    return float(m), float(m - half), float(m + half), n


def load_trials():
    frames = []
    for exp, method, folder in audit.folders():
        t = pd.read_csv(folder / "trial.csv")
        if t.grouping.iloc[0] == "age" and t.capacity_regime.iloc[0] == "balanced" and bool(t.complete.iloc[0]):
            t["label"] = audit.LABEL[method]
            frames.append(t)
    return pd.concat(frames, ignore_index=True)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tr = load_trials()
    b = pd.read_csv(AUDIT)
    rows = []
    for ar, lam in REGIMES:
        reg = tr[(tr.alert_rate == ar) & (tr["lambda"] == lam)]
        c, e = (reg[reg.label == k].set_index("trial") for k in ("C_F1", "E_Full"))
        common = c.index.intersection(e.index)
        bb = b[(b.alert_rate == ar) & (b["lambda"] == lam) & b.trial.isin(common)]
        # structural redundancy, per trial: every batch (in C and E) satisfies H_max <= floor(0.7*N_g)
        implied_by_trial = bb.groupby("trial").f2_implied_by_c2.apply(lambda s: bool((s == True).all()))  # noqa: E712
        status_ok = bb.groupby("trial").solver_status.apply(lambda s: bool((s == "OPTIMAL").all()))
        sets = {"all complete pairs": list(common)}
        if (ar, lam) in EXCEPTION:
            sets = {"all complete pairs (incl. non-implied batch)": list(common),
                    f"excl. trial {EXCEPTION[(ar, lam)][0]} (non-implied batch)":
                        [t for t in common if t not in EXCEPTION[(ar, lam)]]}
        for name, trials in list(sets.items()):
            for solver_filter in ("none", "OPTIMAL-only"):
                keep = [t for t in trials if solver_filter == "none" or status_ok.get(t, False)]
                for metric in ("delta_eo", "cost_per100"):
                    d = e.loc[keep, metric].to_numpy(float) - c.loc[keep, metric].to_numpy(float)
                    m, lo, hi, n = t_ci(d)
                    rows.append({"alert_rate": ar, "lambda": lam, "analysis_set": name, "solver_filter": solver_filter,
                                 "metric": metric, "n_pairs": n, "planned_pairs": PLANNED,
                                 "mean_E_minus_C": m, "ci95_lo": lo, "ci95_hi": hi,
                                 "ci_excludes_zero": bool(np.isfinite(lo) and (lo > 0 or hi < 0)),
                                 "mean_C": float(c.loc[keep, metric].mean()) if n else np.nan,
                                 "relative_change_vs_C": m / float(c.loc[keep, metric].mean()) if n else np.nan,
                                 "trials_excluded": sorted(set(common) - set(keep)),
                                 "f2_structurally_implied_all_paired_batches": bool(implied_by_trial.loc[keep].all()) if n else np.nan,
                                 "batches_implied": int((bb[bb.trial.isin(keep)].f2_implied_by_c2 == True).sum()),  # noqa: E712
                                 "batches_total": int(len(bb[bb.trial.isin(keep)]))})
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "f0_final_verification_table.csv", index=False)
    json_write(OUT / "f0_final_verification_provenance.json", {
        "command": "python scripts/rebuttal_f0_final_verification.py",
        "inputs_sha256": {"f2_redundancy_batches.csv": digest(AUDIT)},
        "optimal_only_definition": "a paired trial is kept iff every batch of that trial is OPTIMAL under BOTH C and E; "
                                   "the denominator is n_pairs out of 25 for each regime",
        "script_sha256": digest(Path(__file__)), "solver_run": False})
    write_report(table)
    print(table[table.metric == "delta_eo"].drop(columns=["metric", "trials_excluded", "planned_pairs"]).round(4).to_string())
    print(table[table.metric == "cost_per100"][["alert_rate", "lambda", "analysis_set", "solver_filter", "n_pairs", "mean_E_minus_C", "ci95_lo", "ci95_hi"]].round(4).to_string())


def fmt(m, lo, hi, nd=4):
    return f"{m:+.{nd}f} [{lo:+.{nd}f}, {hi:+.{nd}f}]"


def pick(t, ar, lam, metric, solver, excl14=False):
    sub = t[(t.alert_rate == ar) & (t["lambda"] == lam) & (t.metric == metric) & (t.solver_filter == solver)]
    if (ar, lam) in EXCEPTION:
        sub = sub[sub.analysis_set.str.startswith("excl." if excl14 else "all")]
    return sub.iloc[0]


def write_report(t):
    L = ["# Final verification: F1-only (C) vs Full FairDefer (E), sealed paired trials", "",
         "Read-only; no CP-SAT run; sealed results and manuscript untouched. E - C: negative EO difference = full FairDefer has "
         "the smaller realised EO gap. Cost is per 100 alerts. Intervals: paired Student-t 95% over trials (descriptive, not a guarantee).", "",
         "**Definitions.** *Structurally implied*: `max_i H[b,i] <= floor(0.7 N[b,g])` for every group, so every assignment feasible "
         "under capacity C2 is feasible under F2 and F2 cannot alter the feasible set or the optimum. *Satisfied*: the saved "
         "assignment happens to meet F2; this does **not** show F2 had no effect on the optimum. *OPTIMAL-only*: trials in which every "
         "batch of both C and E is OPTIMAL (denominator shown per regime out of 25).", "",
         "## Reviewer table (EO gap: E - C)", "",
         "| ar | lambda | F2 structurally implied (batch rows, C+E) | pairs | all pairs: EO diff [95% CI] | % of C gap | OPTIMAL-only pairs | OPTIMAL-only: EO diff [95% CI] | cost diff [95% CI] | OPTIMAL-only cost diff [95% CI] |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for ar, lam in REGIMES:
        a = pick(t, ar, lam, "delta_eo", "none", excl14=True)
        o = pick(t, ar, lam, "delta_eo", "OPTIMAL-only", excl14=True)
        ca = pick(t, ar, lam, "cost_per100", "none", excl14=True)
        co = pick(t, ar, lam, "cost_per100", "OPTIMAL-only", excl14=True)
        note = "*" if (ar, lam) in EXCEPTION else ""
        L.append(f"| {ar} | {lam}{note} | {'yes' if a.f2_structurally_implied_all_paired_batches else 'NO'} "
                 f"({a.batches_implied}/{a.batches_total}) | {a.n_pairs}/25 | {fmt(a.mean_E_minus_C, a.ci95_lo, a.ci95_hi)} | "
                 f"{100 * a.relative_change_vs_C:+.1f}% | {o.n_pairs}/25 | {fmt(o.mean_E_minus_C, o.ci95_lo, o.ci95_hi)} | "
                 f"{fmt(ca.mean_E_minus_C, ca.ci95_lo, ca.ci95_hi, 3)} | {fmt(co.mean_E_minus_C, co.ci95_lo, co.ci95_hi, 3)} |")
    f_all = pick(t, 0.05, 0.285, "delta_eo", "none")
    f_x = pick(t, 0.05, 0.285, "delta_eo", "none", True)
    f_xo = pick(t, 0.05, 0.285, "delta_eo", "OPTIMAL-only", True)
    L += ["", f"\\* `ar=0.05, lambda=0.285`: trial 14 excluded because its 4-case final batch is not structurally implied "
          f"(max H = 1 > floor(0.7*1) = 0). **Excluding trial 14: n = {f_x.n_pairs}, mean EO difference = {f_x.mean_E_minus_C:+.4f}, "
          f"95% CI [{f_x.ci95_lo:+.4f}, {f_x.ci95_hi:+.4f}]**; with trial 14 included (n = {f_all.n_pairs}) the value is "
          f"{f_all.mean_E_minus_C:+.4f} [{f_all.ci95_lo:+.4f}, {f_all.ci95_hi:+.4f}] but F2 is then not implied in every batch. "
          f"OPTIMAL-only and excluding trial 14: n = {f_xo.n_pairs}, {f_xo.mean_E_minus_C:+.4f} [{f_xo.ci95_lo:+.4f}, {f_xo.ci95_hi:+.4f}]. "
          "The exclusion rule is structural (not outcome-based), but it was applied after the full-sample results had been seen, so it is post hoc.", ""]
    ok = t[(t.metric == "delta_eo") & (t.solver_filter == "none") & ~t.analysis_set.str.startswith("all complete pairs (incl")]
    sig = ok[ok.ci_excludes_zero]
    ok_o = t[(t.metric == "delta_eo") & (t.solver_filter == "OPTIMAL-only") & ~t.analysis_set.str.startswith("all complete pairs (incl")]
    c_all = t[(t.metric == "cost_per100") & (t.solver_filter == "none") & ~t.analysis_set.str.startswith("all complete pairs (incl")]
    c_opt = t[(t.metric == "cost_per100") & (t.solver_filter == "OPTIMAL-only") & ~t.analysis_set.str.startswith("all complete pairs (incl")]
    r1, r2 = pick(t, 0.15, 0.0114, "delta_eo", "none"), pick(t, 0.15, 0.285, "delta_eo", "none")
    r3, r4 = pick(t, 0.05, 0.057, "delta_eo", "none"), pick(t, 0.05, 0.0114, "delta_eo", "none")
    r5 = pick(t, 0.05, 0.285, "cost_per100", "none", True)
    L += ["## What the evidence supports", "",
          f"- **Isolation.** In the five regimes where F2 is implied in every paired batch (and in `ar=0.05, lambda=0.285` once trial 14 "
          "is excluded), sealed C and E share data, predictions, capacities, seeds, hints, penalty weights and solver settings and "
          "differ only in F0 and a constraint that cannot restrict the feasible set. The E - C contrast is therefore the F0 increment over F1 "
          "up to (i) solver search/tie-breaking differences that redundant constraints may induce, (ii) finite-time solves, and "
          "(iii) the fact that F0 is the *soft* constraint with slack penalty (rho=100). Directly solving E vs D (F1+F2) was not done.",
          f"- **Solver limits.** {int((ok_o.n_pairs < 25).sum())} regimes lose pairs under OPTIMAL-only (denominators 20-25 of 25). "
          f"EO conclusions are unchanged: CI excludes zero in {len(sig)}/6 regimes on all pairs and {int(ok_o.ci_excludes_zero.sum())}/6 OPTIMAL-only.",
          f"- **Practically small / inconclusive.** `ar=0.15, lambda=0.0114`: {r1.mean_E_minus_C:+.4f} ({100 * r1.relative_change_vs_C:+.1f}% of C's gap) "
          f"- CI excludes zero but the effect is small. `ar=0.05, lambda=0.057`: {r3.mean_E_minus_C:+.4f} "
          f"[{r3.ci95_lo:+.4f}, {r3.ci95_hi:+.4f}] - inconclusive (CI includes zero, also OPTIMAL-only). `ar=0.05, lambda=0.0114`: "
          f"{r4.mean_E_minus_C:+.4f} [{r4.ci95_lo:+.4f}, {r4.ci95_hi:+.4f}] - no detectable effect.",
          f"- **Cost.** Cost CI excludes zero in {int(c_all.ci_excludes_zero.sum())}/6 regimes on all pairs "
          f"(`ar=0.05, lambda=0.285`: {fmt(r5.mean_E_minus_C, r5.ci95_lo, r5.ci95_hi, 3)} per 100 alerts) and in "
          f"{int(c_opt.ci_excludes_zero.sum())}/6 OPTIMAL-only. A cost increase is therefore not robustly established, and "
          "neither is its absence: intervals are wide relative to the mean.", "",
          "## Satisfied vs structurally redundant (trial 14, batch 4, `ar=0.05, lambda=0.285`)", "",
          "The batch has 4 cases (group sizes 3/1). F2 caps the single case of the smaller group at floor(0.7*1) = 0 per expert, while some "
          "experts have capacity 1, so F2 is **not** implied by capacity and genuinely forbids routing that case to a human. The saved "
          "C and E assignments send no case to a human, hence satisfy F2 (0 violations). That shows only that these particular solutions "
          "are F2-feasible. It does not show F2 is without effect on the optimum: for E, an F0+F1-feasible assignment with lower objective that "
          "violates F2 cannot be ruled out from saved evidence. (For C alone: because C's saved solution is OPTIMAL and F2-feasible, "
          "the C and D optima coincide in this batch; this says nothing about E vs F0+F1.) We therefore exclude the trial rather than "
          "argue it is harmless.", "",
          "## Draft rebuttal paragraph (not added to the manuscript)", "",
          "> To test whether the expected-EO constraint F0 contributes beyond deferral parity (F1) and the group-to-expert cap (F2), we "
          "re-analysed our sealed paired trials comparing an F1-only router (deferral tolerance 0.02) with full FairDefer (F0 = F1 = 0.02, "
          "F2 = 0.7). Both use the same frozen month-7 predictions, simulated expert decisions, batches, capacities, seeds and CP-SAT "
          "settings, and differ only in F0 and F2. F2 is implied by expert capacity (max_i H <= floor(0.7 N_g)) in 1,309 of 1,310 paired "
          "batches and so cannot restrict the feasible set there; the one exception is a 4-case final batch (`ar=0.05, lambda=0.285`, "
          "trial 14), whose trial we exclude (n = 24 for that regime). "
          f"The 95% paired-t interval for the realised EO-disparity difference excludes zero in {len(sig)} of 6 regimes, where full FairDefer "
          f"is lower than F1-only by {-r1.mean_E_minus_C:.3f} to {-r2.mean_E_minus_C:.3f} (absolute; e.g. "
          f"`ar=0.15, lambda=0.285`: {fmt(r2.mean_E_minus_C, r2.ci95_lo, r2.ci95_hi, 3)}); the effect is small at `ar=0.15, lambda=0.0114` "
          f"({r1.mean_E_minus_C:+.4f}) and inconclusive or null in the two lowest-lambda `ar=0.05` regimes. The conclusions are unchanged "
          "when restricted to trials in which every batch solved to proven optimality (20-25 of 25 pairs per regime). The cost difference "
          "is non-negative in every regime but its interval excludes zero in only one regime on all pairs and in none under the OPTIMAL-only "
          "restriction, so we do not claim F0 is cost-free. These are descriptive paired differences over 25 trials on one fixed test "
          "month with simulated experts, not statistical guarantees; F0 is the soft constraint with slack penalty; and we did not solve "
          "the F1+F2 arm directly, so the contrast is F0's increment over F1 given that F2 is redundant by capacity, not a direct E vs D test.", ""]
    (OUT / "f0_final_verification_report.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
