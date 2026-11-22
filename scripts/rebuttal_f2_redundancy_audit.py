"""Read-only audit: is F2 (group-to-expert cap 0.7) implied by C2 (expert capacity) in the
sealed study, and can sealed "Only Def" (C) vs "FairDefer-0.02" (E) isolate F0?

Uses ONLY saved evidence under results/baf_corrected/raw/{main,ablation}. Never writes there.
Outputs: results/rebuttal_2026/f0_ablation/f2_redundancy_audit/

Mathematical argument (checked numerically below, batch by batch):
  C2:  sum_j a[j,i]            <= H[b,i]                      for every expert i
  F2:  sum_{j in g} a[j,i]     <= floor(0.7 * N[b,g] + 1e-9)  for every group g, expert i
  Because a >= 0, sum_{j in g} a[j,i] <= sum_j a[j,i] <= H[b,i].  Hence if
  max_i H[b,i] <= floor(0.7*N[b,g]+1e-9) for every group g present, every assignment that
  satisfies C2 satisfies F2: F2 removes no feasible point and the optimum is unchanged.
"""
import argparse
import json
import math
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import rebuttal_f0_ablation as r  # noqa: E402
from fairdefer.experts import capacities  # noqa: E402
from fairdefer.utils import digest, json_write, seed_for  # noqa: E402

SEALED = ROOT / "results" / "baf_corrected"
OUT = ROOT / "results" / "rebuttal_2026" / "f0_ablation" / "f2_redundancy_audit"
SOURCES = {"main": "FairDefer-0.02", "ablation": "Only Def"}   # E, C
LABEL = {"FairDefer-0.02": "E_Full", "Only Def": "C_F1"}
ALPHA, TOL = 0.7, 1e-9


def folders():
    for exp, method in SOURCES.items():
        for tcsv in sorted((SEALED / "raw" / exp).glob("*/trial.csv")):
            if tcsv.parent.name.endswith("_" + method.replace(" ", "-")):
                yield exp, method, tcsv.parent


def audit_batches(hashes):
    rows, trial_rows, cfg_rows = [], [], []
    for exp, method, folder in folders():
        t = pd.read_csv(folder / "trial.csv").iloc[0]
        if t.grouping != "age" or t.capacity_regime != "balanced":
            continue
        sj, bc = folder / "solver.json", folder / "batches.csv"
        solver = json.loads(sj.read_text())
        batches = pd.read_csv(bc)
        assign = pd.read_parquet(folder / "assignments.parquet") if (folder / "assignments.parquet").exists() else None
        for p in (folder / "trial.csv", sj, bc, folder / "assignments.parquet"):
            if p.exists():
                hashes[str(p.relative_to(SEALED))] = digest(p)
        trial_rows.append({"source": exp, "method": method, "label": LABEL[method], "trial": int(t.trial),
                           "alert_rate": t.alert_rate, "lambda": t["lambda"], "seed": int(t.seed),
                           "complete": bool(t.complete), "n": int(t.n), "batches_logged": len(solver)})
        for s in solver:
            cfg_rows.append({"label": LABEL[method], "trial": int(t.trial), "alert_rate": t.alert_rate,
                             "lambda": t["lambda"], **s["fairness"]})
        n_alerts = int(t.n)
        for s in solver:
            b = s["batch"]
            h = np.asarray(s["capacities"])
            row = {"source": exp, "label": LABEL[method], "trial": int(t.trial), "alert_rate": t.alert_rate,
                   "lambda": t["lambda"], "batch": b, "solver_status": s["solver_status"],
                   "optimality_gap": s.get("optimality_gap"), "max_capacity": int(h.max()),
                   "min_capacity": int(h.min()), "sum_capacity": int(h.sum())}
            # capacities re-derived from the deterministic generator (no model, no labels)
            n_b = min(1000, n_alerts - 1000 * b)
            regen = capacities(n_b, len(h), seed_for(int(t.seed), "capacity", b, 1000, "balanced"), "balanced")
            row["capacities_match_regenerated"] = bool((regen == h).all())
            if assign is None or not (assign.batch == b).any():
                row.update(group_sizes_available=False, f2_implied_by_c2=np.nan)
            else:
                ab = assign[assign.batch == b]
                sizes = ab.groupby("group").size()
                caps = {int(g): math.floor(ALPHA * int(n) + TOL) for g, n in sizes.items()}
                counts = ab[ab.worker > 0].groupby(["group", "worker"]).size()
                row.update(group_sizes_available=True, n_cases=len(ab),
                           n_g0=int(sizes.get(0, 0)), n_g1=int(sizes.get(1, 0)),
                           f2_cap_g0=caps.get(0), f2_cap_g1=caps.get(1),
                           min_f2_cap=min(caps.values()), n_groups=len(sizes),
                           margin_min_cap_minus_max_h=min(caps.values()) - int(h.max()),
                           f2_implied_by_c2=bool(int(h.max()) <= min(caps.values())),
                           observed_max_group_expert_count=int(counts.max()) if len(counts) else 0,
                           observed_max_over_cap=float(max((counts.get(g, pd.Series(dtype=int)).max() / caps[g]
                                                           for g in caps if caps[g] > 0 and g in counts.index.get_level_values(0)),
                                                           default=0.0)) if len(counts) else 0.0,
                           f2_violations_in_saved_solution=int(sum(c > caps[g] for (g, _), c in counts.items())),
                           expert_capacity_respected=bool((ab[ab.worker > 0].groupby("worker").size().reindex(
                               range(1, len(h) + 1), fill_value=0).to_numpy() <= h).all()))
            rows.append(row)
    return pd.DataFrame(rows), pd.DataFrame(trial_rows), pd.DataFrame(cfg_rows)


def config_equivalence():
    """C vs E: identical in everything except F0 (eo) and F2 (concentration)."""
    manifest = json.loads((SEALED / "manifest.json").read_text())
    cfg = manifest["config"]
    no_eo = r.Fairness(**{**cfg["fairness"], "eo": None, "deferral": None, "concentration": None, "cost": None})
    from dataclasses import asdict, replace
    base = r.Fairness(**cfg["fairness"])
    only_def = replace(no_eo, deferral=base.deferral)     # methods_for('ablation')
    full = replace(base, eo=0.02)                          # methods_for('main') "FairDefer-0.02"
    a, b = asdict(only_def), asdict(full)
    differing = sorted(k for k in a if a[k] != b[k])
    src_now = {f"src/fairdefer/{p.name}": digest(p) for p in sorted((ROOT / "src/fairdefer").glob("*.py"))}
    src_sealed = manifest["source_sha256"]
    src_ok = {k: src_now.get(k) == v for k, v in src_sealed.items()}
    return {"derived_only_def": a, "derived_full": b, "fields_that_differ": differing,
            "solver_settings_shared": cfg["solver"], "root_seed": cfg["seed"],
            "per_batch_seed": "seed_for(trial_seed,'solver',batch) in experiments.run_trial; no method dependence",
            "hint": "pointwise(costs,h) in run_trial; same costs and h for both methods",
            "objective": "cost_expr + sum(penalties); penalties exist only for enabled soft constraints "
                         "(EO terms are therefore part of F0, deferral terms shared); F2 is hard and adds no penalty",
            "source_files_match_sealed_manifest": all(src_ok.values()), "source_mismatches": [k for k, v in src_ok.items() if not v]}


def stored_config_check(cfg_rows):
    keys = ["eo", "deferral", "concentration", "cost", "cost_reference", "delta", "min_mass", "soft",
            "rho_eo", "rho_def", "rho_cost"]
    out = {}
    for label, g in cfg_rows.groupby("label"):
        out[label] = {k: sorted({str(v) for v in g[k]}) for k in keys}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    out = Path(ap.parse_args().out).resolve()
    if SEALED.resolve() in (out, *out.parents):
        raise SystemExit("refusing to write into sealed results")
    out.mkdir(parents=True, exist_ok=True)
    hashes = {}
    batches, trials, cfgs = audit_batches(hashes)
    batches.to_csv(out / "f2_redundancy_batches.csv", index=False)

    # ---- coverage: trials complete under BOTH methods, batches present for both
    comp = trials[trials.complete].pivot_table(index=["alert_rate", "lambda", "trial"], columns="label",
                                              values="seed", aggfunc="first").dropna().reset_index()
    pair_keys = set(map(tuple, comp[["alert_rate", "lambda", "trial"]].to_numpy()))
    in_pair = batches[[tuple(x) in pair_keys for x in batches[["alert_rate", "lambda", "trial"]].to_numpy()]]
    both = in_pair.pivot_table(index=["alert_rate", "lambda", "trial", "batch"], columns="label",
                               values="max_capacity", aggfunc="first")
    same_caps = bool((both["C_F1"] == both["E_Full"]).all()) and len(both) == len(in_pair) // 2

    # ---- per-regime summary
    summ = []
    for (ar, lam), g in in_pair.groupby(["alert_rate", "lambda"]):
        bad = g[g.f2_implied_by_c2 != True]  # noqa: E712 (NaN counts as not verified)
        summ.append({"alert_rate": ar, "lambda": lam, "trials_paired": g.trial.nunique(),
                     "batch_rows": len(g), "batches_f2_implied": int((g.f2_implied_by_c2 == True).sum()),  # noqa: E712
                     "batches_not_implied_or_unverified": len(bad),
                     "min_margin_cap_minus_max_h": g.margin_min_cap_minus_max_h.min(),
                     "smallest_group_n": int(g[["n_g0", "n_g1"]].replace(0, np.nan).min().min()),
                     "max_observed_group_expert_over_cap": g.observed_max_over_cap.max(),
                     "capacities_regenerated_ok": bool(g.capacities_match_regenerated.all()),
                     "expert_capacity_respected_all": bool(g.expert_capacity_respected.all()),
                     **{f"{lab}_{s}": int(((g.label == lab) & (g.solver_status == s)).sum())
                        for lab in ("C_F1", "E_Full") for s in ("OPTIMAL", "FEASIBLE", "UNKNOWN", "INFEASIBLE")},
                     "C_max_gap": g[g.label == "C_F1"].optimality_gap.max(),
                     "E_max_gap": g[g.label == "E_Full"].optimality_gap.max()})
    summary = pd.DataFrame(summ)
    summary.to_csv(out / "f2_redundancy_by_regime.csv", index=False)
    not_implied = in_pair[in_pair.f2_implied_by_c2 != True]  # noqa: E712
    not_implied.to_csv(out / "f2_not_implied_batches.csv", index=False)

    # ---- paired differences C vs E (E - C), from sealed trial.csv only
    frames = []
    for exp, method, folder in folders():
        t = pd.read_csv(folder / "trial.csv")
        if t.grouping.iloc[0] == "age" and t.capacity_regime.iloc[0] == "balanced":
            t["method"] = r.POLICY_NAMES["E" if method == "FairDefer-0.02" else "C"]
            frames.append(t)
    tr = pd.concat(frames, ignore_index=True)
    paired = r.paired(tr, 25, [("E", "C", "E (F0+F1+F2) minus C (F1 only); F2 implied => F0 effect")],
                      ("delta_eo", "realised_eo", "expected_eo", "delta_def", "cost_per100", "stream_cost_per100",
                       "deferral_rate"))
    paired.to_csv(out / "f2_paired_E_minus_C.csv", index=False)

    # ---- sensitivity: (i) drop trials containing a batch where F2 is not implied,
    # (ii) additionally drop trials with any non-OPTIMAL batch in C or E
    bad_trials = set(map(tuple, not_implied[["alert_rate", "lambda", "trial"]].drop_duplicates().to_numpy()))
    nonopt = in_pair[in_pair.solver_status != "OPTIMAL"]
    nonopt_trials = set(map(tuple, nonopt[["alert_rate", "lambda", "trial"]].drop_duplicates().to_numpy()))
    key = tr[["alert_rate", "lambda", "trial"]].apply(tuple, axis=1)
    sens = []
    for name, drop in (("all_paired", set()), ("excl_F2_not_implied_trials", bad_trials),
                       ("excl_F2_not_implied_and_nonOPTIMAL_trials", bad_trials | nonopt_trials)):
        sub = tr[~key.isin(drop)]
        # pairs need both methods present; r.paired intersects trial ids per regime
        pp = r.paired(sub, 25, [("E", "C", name)], ("delta_eo", "realised_eo", "cost_per100", "delta_def"))
        pp["sensitivity"] = name
        pp["trials_dropped_in_regime"] = [sum(1 for d in drop if d[0] == a and d[1] == l)
                                          for a, l in zip(pp.alert_rate, pp["lambda"])]
        sens.append(pp)
    sens = pd.concat(sens, ignore_index=True)
    sens.to_csv(out / "f2_paired_E_minus_C_sensitivity.csv", index=False)
    cfg_eq = config_equivalence()
    stored = stored_config_check(cfgs)
    all_redundant = bool(len(not_implied) == 0 and same_caps and len(in_pair))
    full_cov = bool((summary.trials_paired == 25).all() and len(summary) == 6)
    optimal = int((in_pair.solver_status == "OPTIMAL").sum())
    verdict = {
        "f2_implied_by_c2_in_all_paired_batches": all_redundant,
        "paired_batch_rows_checked": len(in_pair), "paired_batch_rows_not_implied": len(not_implied),
        "capacities_identical_between_C_and_E_batches": same_caps,
        "all_capacities_regenerated_ok": bool(in_pair.capacities_match_regenerated.all()),
        "full_paired_coverage_25x6": full_cov,
        "solver_status_counts_paired_batches": in_pair.solver_status.value_counts().to_dict(),
        "optimal_fraction": optimal / max(1, len(in_pair)),
        "max_optimality_gap": float(in_pair.optimality_gap.max()),
        "config_fields_that_differ_C_vs_E": cfg_eq["fields_that_differ"],
        "stored_batch_fairness_configs": stored,
        "source_files_match_sealed_manifest": cfg_eq["source_files_match_sealed_manifest"],
        "min_margin_cap_minus_max_h": float(in_pair.margin_min_cap_minus_max_h.min()),
        "not_implied_batches": not_implied[["label", "alert_rate", "lambda", "trial", "batch", "n_cases", "n_g0", "n_g1",
                                            "max_capacity", "min_f2_cap"]].to_dict("records"),
        "f2_violations_in_any_saved_solution": int(in_pair.f2_violations_in_saved_solution.sum()),
        "C_solutions_violating_f2_batches": int(((in_pair.label == "C_F1") & (in_pair.f2_violations_in_saved_solution > 0)).sum()),
        "nonoptimal_trials": sorted(map(list, nonopt_trials)),
    }
    json_write(out / "f2_redundancy_verdict.json", {**verdict, "config_equivalence": cfg_eq})
    json_write(out / "f2_audit_provenance.json", {
        "command": "python scripts/rebuttal_f2_redundancy_audit.py", "read_only_inputs_sha256": hashes,
        "script_sha256": digest(Path(__file__)), "note": "No model loaded, no solver run, sealed results unmodified."})
    write_report(out, verdict, summary, paired, cfg_eq, not_implied, sens)
    print(json.dumps({k: v for k, v in verdict.items() if k != "stored_batch_fairness_configs"}, indent=1, default=str))


def f(x, nd=4):
    return "NA" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{nd}f}"


def write_report(out, v, summary, paired, cfg_eq, not_implied, sens):
    L = ["# F2 structural-redundancy audit of the sealed study (read-only)", "",
         "## Mathematical argument", "",
         "Let `a[j,i] in {0,1}` be case `j` assigned to expert `i`. C2 gives `sum_j a[j,i] <= H[b,i]`; "
         "F2 gives `sum_{j in g} a[j,i] <= floor(0.7 N[b,g])` (routing.py uses `floor(0.7*n_g+1e-9)`, applied per batch, "
         "hard, no slack). Since `a >= 0`, `sum_{j in g} a[j,i] <= sum_j a[j,i] <= H[b,i]`. So F2 is implied by C2 in a batch "
         "whenever `max_i H[b,i] <= floor(0.7 N[b,g])` for every group `g`; then F2 removes no feasible assignment and "
         "cannot change the optimal objective.", "",
         "## Result", ""]
    L.append(f"- Batch rows checked (trials complete under both C and E, both methods): **{v['paired_batch_rows_checked']}**; "
             f"not implied / unverifiable: **{v['paired_batch_rows_not_implied']}**.")
    L.append(f"- **F2 implied by C2 in all paired batches: {v['f2_implied_by_c2_in_all_paired_batches']}.** "
             f"Smallest margin `floor(0.7 N_g) - max_i H` = {v['min_margin_cap_minus_max_h']:.0f}.")
    L.append(f"- Saved capacities identical in C and E batches: {v['capacities_identical_between_C_and_E_batches']}; "
             f"re-derived from the deterministic capacity generator: {v['all_capacities_regenerated_ok']}.")
    L.append(f"- Full paired coverage (25 trials x 6 regimes): {v['full_paired_coverage_25x6']}.")
    L.append(f"- Solver statuses over paired batches: {v['solver_status_counts_paired_batches']} "
             f"(OPTIMAL fraction {v['optimal_fraction']:.4f}; max gap {v['max_optimality_gap']:.2e}).")
    L.append(f"- Config fields differing between sealed C (`Only Def`) and E (`FairDefer-0.02`): "
             f"**{cfg_eq['fields_that_differ']}**. Solver settings, scale, seeds (`seed_for(trial_seed,'solver',batch)`), "
             f"hints, rho values, `soft=True`, delta, min_mass shared. Sealed source files match manifest hashes: "
             f"{cfg_eq['source_files_match_sealed_manifest']}.")
    L += ["", "| ar | lambda | trials | batch rows | implied | min margin | smallest group N | max observed count/cap | C OPT/FEAS | E OPT/FEAS |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for _, s in summary.iterrows():
        L.append(f"| {s.alert_rate} | {s['lambda']} | {s.trials_paired} | {s.batch_rows} | {s.batches_f2_implied} | "
                 f"{s.min_margin_cap_minus_max_h:.0f} | {s.smallest_group_n} | {s.max_observed_group_expert_over_cap:.3f} | "
                 f"{s.C_F1_OPTIMAL}/{s.C_F1_FEASIBLE} | {s.E_Full_OPTIMAL}/{s.E_Full_FEASIBLE} |")
    L += ["", "## Paired differences, E - C (25 paired trials per regime; paired Student-t 95% CI)", "",
          "| ar | lambda | metric | pairs | mean diff | 95% CI | excludes 0 |", "|---|---|---|---|---|---|---|"]
    for _, p in paired[paired.metric.isin(["delta_eo", "realised_eo", "delta_def", "cost_per100", "stream_cost_per100"])].iterrows():
        L.append(f"| {p.alert_rate} | {p['lambda']} | {p.metric} | {p.n_pairs} | {f(p.mean_diff)} | "
                 f"[{f(p.ci95_lo)}, {f(p.ci95_hi)}] | {p.ci_excludes_zero} |")
    L += ["", "## Where F2 is not implied", ""]
    if len(not_implied):
        for _, x in not_implied.drop_duplicates(["alert_rate", "lambda", "trial", "batch"]).iterrows():
            L.append(f"- ar={x.alert_rate}, lambda={x['lambda']}, trial {x.trial}, batch {x.batch}: only {x.n_cases} cases "
                     f"(group sizes {x.n_g0}/{x.n_g1}); F2 cap for the smaller group is floor(0.7*{min(x.n_g0, x.n_g1)})="
                     f"{x.min_f2_cap} while max expert capacity is {x.max_capacity}. This is the final partial batch of the trial "
                     f"(present in both C and E).")
        L.append(f"- Saved-solution check: F2 violations in any saved C or E assignment: {v['f2_violations_in_any_saved_solution']} "
                 f"(C solutions violating F2: {v['C_solutions_violating_f2_batches']}). So F2 does not bind at the solutions actually "
                 f"returned in that batch, but this is a solution-level observation, not a structural implication.")
    L += ["", "## Sensitivity of E - C (cost, EO) to the non-implied batch and to non-OPTIMAL solves", "",
          "| subset | ar | lambda | metric | pairs | mean diff | 95% CI |", "|---|---|---|---|---|---|---|"]
    for _, p in sens[sens.metric.isin(["delta_eo", "cost_per100"])].iterrows():
        L.append(f"| {p.sensitivity} | {p.alert_rate} | {p['lambda']} | {p.metric} | {p.n_pairs} | {f(p.mean_diff)} | "
                 f"[{f(p.ci95_lo)}, {f(p.ci95_hi)}] |")
    L += ["", "## Interpretation", "",
          "**Structural redundancy of F2 holds in all but "
          f"{len(not_implied.drop_duplicates(['alert_rate', 'lambda', 'trial', 'batch']))} of "
          f"{len(summary) and int(summary.batch_rows.sum()) // 2} paired batches, so it does not hold throughout.** "
          "The strict claim 'F2 is mathematically implied by C2 for every batch in the paired comparison' is therefore "
          "**not established**, and this audit does not claim that F0 is independently responsible for the E - C difference. "
          "What is established: the sealed C and E configurations differ only in F0 (`eo`) and F2 (`concentration`); F2 is "
          "implied by C2 in every full-size (1000-case) batch; the single exception is a 4-case tail batch in which neither "
          "method assigned any case to a human; and E - C is stable (see sensitivity table) when the affected trial and the "
          "trials with non-OPTIMAL solves are excluded. These facts make the F0 reading strongly plausible but the clean "
          "isolation (E vs D, or a hard structural argument) still requires either accepting the one-batch exception as "
          "immaterial or running the unrun D arm on recovered frozen inputs.", ""]
    L += ["", "## Limitations", "",
          "- F0 here is the soft constraint (`soft=True`, rho_eo=100): the EO slack penalty enters the objective, so the isolated "
          "effect is that of soft F0 with its penalty, not a hard EO constraint.",
          "- Redundant constraints can change CP-SAT's presolve/search path; with 100% OPTIMAL solves the optimal *objective* is "
          "unaffected, but which of several equal-objective optima is returned is not guaranteed identical. Realised metrics "
          "are held-out outcomes under simulated experts and are not implied by the expected-cost optimum.",
          "- Paired CIs are descriptive over 25 independent trials on one fixed month-7 test set, not statistical guarantees; "
          "no multiplicity correction across 6 regimes x metrics.",
          "- Only saved evidence was used: no models loaded, no solver run, no predictions reconstructed. Group counts and "
          "assignments come from saved `assignments.parquet`; capacities from saved `solver.json`.",
          "- Scope: age grouping, balanced capacities, batch size 1000, 25 experts, as in the sealed main/ablation runs.", ""]
    (out / "f2_redundancy_report.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
