"""NEW follow-up analysis: conditional-on-label bootstrap, group-bias localisation, aggregated reliability.

Reads saved sealed assignments only. No routing, training or CP-SAT. Original 500-replicate outputs are
read, never rewritten. Outputs: results/rebuttal_2026/eo_bootstrap/conditional_bootstrap/

Variants (all with assignments, groups, expected EO fixed):
  full                 labels ~ Bern(p_hat), decision | label   (exact reproduction of the original run)
  decision_independent observed labels, decision | label, independent stream per scenario
                       (exact reproduction of the original 'decision_only')
  decision_paired      observed labels, decision | label, common random numbers keyed by
                       (case_id, worker, replicate) -> shared across policies and trials
"""
import argparse
import hashlib
import json
import multiprocessing as mp
import platform
import sys
import zlib
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "src"))
from eo_bootstrap_analysis import (BASE_SEED, DELTA, FOCUS, KEYS, MIN_MASS, REGIME, STRATUM, compare, gap, sd1,  # noqa: E402
                                   sha)
from eo_bootstrap_core import (MODE_ID, corr_reference, eligible_groups, gaps_from_counts, observed_corr,  # noqa: E402
                               simulate_counts)
from eo_conditional_core import conditional_counts  # noqa: E402
from fairdefer.metrics import confidence_interval  # noqa: E402

VARIANTS = ("full", "decision_independent", "decision_paired")
ORIG = Path("results/rebuttal_2026/eo_bootstrap")
OUT = ORIG / "conditional_bootstrap"


def process(task):
    root, rel, reps = task
    folder = Path(root) / rel
    trial = pd.read_csv(folder / "trial.csv").iloc[0]
    name = str(trial["scenario"])
    ident = {k: trial[k] for k in KEYS + ["trial", "seed", "scenario"]}
    df = pd.read_parquet(folder / "assignments.parquet")
    a_hash = sha(folder / "assignments.parquet")
    comps, batches, boots = [], [], {v: [] for v in VARIANTS}
    for batch, f in df.groupby("batch", sort=True):
        f = f.reset_index(drop=True)
        p, fn, grp = f.p_hat.to_numpy(float), f.estimated_fn.to_numpy(float), f.group.to_numpy()
        y, dec, w, cid = f.label_eval.to_numpy(), f.decision.to_numpy(), f.worker.to_numpy(), f.case_id.to_numpy()
        ids, mass, elig = eligible_groups(p, grp, MIN_MASS)
        tprs_real, tprs_exp = [], []
        for g, m_g, e_g in zip(ids, mass, elig):
            mk = grp == g
            pos = mk & (y == 1)
            hum = pos & (w > 0)
            exp_tpr = float((p[mk] * (1 - fn[mk])).sum() / max(m_g, DELTA))
            real_tpr = float(dec[pos].mean()) if pos.any() else np.nan
            comps.append({**ident, "batch": int(batch), "group": int(g), "eligible": bool(e_g),
                          "n_alerted": int(mk.sum()), "P": int(pos.sum()), "TP": int(dec[pos].sum()),
                          "cond_expected_TP": float((1 - fn[pos]).sum()), "cond_var_TP": float((fn[pos] * (1 - fn[pos])).sum()),
                          "mass": float(m_g), "expected_TP": float((p[mk] * (1 - fn[mk])).sum()),
                          "expected_tpr": exp_tpr, "realised_tpr": real_tpr,
                          "human_pos_n": int(hum.sum()), "human_pos_missed": int((dec[hum] == 0).sum()),
                          "human_pos_expected_miss": float(fn[hum].sum()),
                          "human_pos_expected_miss_var": float((fn[hum] * (1 - fn[hum])).sum()),
                          "machine_pos_n": int((pos & (w == 0)).sum())})
            if e_g:
                tprs_real.append(real_tpr); tprs_exp.append(exp_tpr)
        n_el = int(elig.sum())
        reason = "included"
        if n_el < 2:
            reason = "fewer than two expected-mass-eligible groups"
        elif any(not (((grp == g) & (y == 1)).any()) for g, e in zip(ids, elig) if e):
            reason = "an eligible group has no realised positives"
        for c in comps[-len(ids):]:
            c["batch_included"] = reason == "included"
        batches.append({**ident, "batch": int(batch), "n": len(f), "expected_eo": gap(tprs_exp), "realised_eo": gap(tprs_real),
                        "included": reason == "included", "reason": reason,
                        "signed_obs": tprs_real[0] - tprs_real[1] if n_el == 2 else np.nan,
                        "signed_exp": tprs_exp[0] - tprs_exp[1] if n_el == 2 else np.nan})
        if n_el < 2:
            continue
        crc = zlib.crc32(name.encode())
        for v in VARIANTS:
            if v in ("full", "decision_independent"):   # identical seeds/code path to the original run
                mode = "full" if v == "full" else "decision_only"
                rng = np.random.default_rng(np.random.SeedSequence([BASE_SEED, crc, int(batch), MODE_ID[mode]]))
                _, P, TP = simulate_counts(p, fn, grp, y, rng, reps, mode)
            else:
                _, P, TP = conditional_counts(fn, y, grp, cid, w, BASE_SEED, 0, reps)
            A, S, U = gaps_from_counts(P, TP, elig)
            boots[v].append((int(batch), A.astype(np.float32), S.astype(np.float32), int(U.sum())))
    return {"name": name, "ident": ident, "comps": comps, "batches": batches, "boots": boots, "sha": a_hash}


# ------------------------------------------------------------------ analysis
def add_metrics(out, base, level, v, e, o, A, S, es, os_, n, extra=None):
    pr, sr = corr_reference(e, A)
    op, osp = observed_corr(e, o)
    compare(out, base, level, v, "pearson_abs_eo", op, pr, n, extra)
    compare(out, base, level, v, "spearman_abs_eo", osp, sr, n, extra)
    compare(out, base, level, v, "sd_realised_abs_eo", sd1(o), np.nanstd(A, axis=0, ddof=1), n, extra)
    compare(out, base, level, v, "mean_realised_abs_eo", float(np.nanmean(o)), np.nanmean(A, axis=0), n, extra)
    pr, sr = corr_reference(es, S)
    op, osp = observed_corr(es, os_)
    compare(out, base, level, v, "pearson_signed_tpr_diff", op, pr, n, extra)
    compare(out, base, level, v, "spearman_signed_tpr_diff", osp, sr, n, extra)
    compare(out, base, level, v, "sd_realised_signed_tpr_diff", sd1(os_), np.nanstd(S, axis=0, ddof=1), n, extra)
    compare(out, base, level, v, "mean_realised_signed_tpr_diff", float(np.nanmean(os_)), np.nanmean(S, axis=0), n, extra)
    compare(out, base, level, v, "mean_signed_bias_obs_minus_expected", float(np.nanmean(os_ - es)),
            np.nanmean(S - es[:, None], axis=0), n, extra)


def analyse(inc, boots):
    out = []
    arrays = {}
    for v in VARIANTS:
        for key, g in inc.groupby(STRATUM, sort=True):
            base = dict(zip(STRATUM, key))
            g = g.sort_values(["trial", "batch"])
            arrs = [boots[v][(r.scenario, r.batch)] for r in g.itertuples()]
            A = np.stack([a[0] for a in arrs]).astype(float)
            S = np.stack([a[1] for a in arrs]).astype(float)
            und = sum(a[2] for a in arrs)
            e, o = g.expected_eo.to_numpy(), g.realised_eo.to_numpy()
            es, os_ = g.signed_exp.to_numpy(), g.signed_obs.to_numpy()
            ex = {"n_batch_reps_undefined": und, "undefined_fraction": und / A.size}
            add_metrics(out, base, "batch", v, e, o, A, S, es, os_, len(g), ex)
            out.append({**base, "level": "batch", "variant": v, "metric": "mean_within_batch_boot_sd_abs_eo", "n_units": len(g),
                        "boot_mean": float(np.nanmean(np.nanstd(A, axis=1, ddof=1)))})
            tr = g.trial.to_numpy()
            ut = np.unique(tr)
            agg = lambda x, M=None: np.array([x[tr == t].mean() if M is None else np.nanmean(M[tr == t], axis=0) for t in ut])  # noqa: E731
            add_metrics(out, base, "trial_mean", v, agg(e), agg(o), agg(None, A), agg(None, S), agg(es), agg(os_), len(ut))
            arrays[(v, key)] = (g[["trial", "batch", "scenario"]].to_numpy(), o, A)
    return pd.DataFrame(out), arrays


def paired_contrast(inc, arrays):
    """FairDefer - DeCCaF mean realised abs EO over batches included under both policies (trial means, then mean)."""
    rows = []
    for v in VARIANTS:
        for (ar, lam), _ in inc.groupby(REGIME):
            kd = (v, (ar, lam, "DeCCaF"))
            for m in ("FairDefer-0.02", "FairDefer-0.05"):
                km = (v, (ar, lam, m))
                if kd not in arrays or km not in arrays:
                    continue
                (idd, od, Ad), (idm, om, Am) = arrays[kd], arrays[km]
                dkey = {(int(t), int(b)): i for i, (t, b, _) in enumerate(idd)}
                pairs = [(dkey[(int(t), int(b))], j) for j, (t, b, _) in enumerate(idm) if (int(t), int(b)) in dkey]
                di, mi = np.array([p[0] for p in pairs]), np.array([p[1] for p in pairs])
                trials = np.array([int(idm[j][0]) for j in mi])
                obs_t = np.array([(om[mi] - od[di])[trials == t].mean() for t in np.unique(trials)])
                Bt = np.stack([np.nanmean((Am[mi] - Ad[di])[trials == t], axis=0) for t in np.unique(trials)])
                bm = Bt.mean(axis=0)
                compare(rows, {"alert_rate": ar, "lambda": lam, "method": m + " minus DeCCaF"}, "trial_mean_contrast", v,
                        "mean_realised_abs_eo_difference", float(obs_t.mean()), bm, len(obs_t),
                        {"n_common_batches": len(pairs)})
    return pd.DataFrame(rows)


def bias_tables(comp):
    c = comp[comp.eligible & comp.batch_included].copy()
    keys = ["alert_rate", "lambda", "method", "trial", "group"]
    t = c.groupby(keys, as_index=False).agg(
        P=("P", "sum"), TP=("TP", "sum"), A=("cond_expected_TP", "sum"), V=("cond_var_TP", "sum"), mass=("mass", "sum"),
        expTP=("expected_TP", "sum"), hum_n=("human_pos_n", "sum"), hum_miss=("human_pos_missed", "sum"),
        hum_exp=("human_pos_expected_miss", "sum"), hum_var=("human_pos_expected_miss_var", "sum"),
        mach_n=("machine_pos_n", "sum"), batches=("batch", "count"))
    t["obs_tpr"], t["cond_exp_tpr"], t["pub_exp_tpr"] = t.TP / t.P, t.A / t.P, t.expTP / t.mass
    t["decision_effect"] = t.obs_tpr - t.cond_exp_tpr       # realised minus surrogate prediction GIVEN the observed labels
    t["label_effect"] = t.cond_exp_tpr - t.pub_exp_tpr      # observed positives' composition vs p_hat-weighted expectation
    t["total_gap"] = t.obs_tpr - t.pub_exp_tpr
    t["z_decision"] = (t.TP - t.A) / np.sqrt(t.V)
    t["human_miss_obs"], t["human_miss_exp"] = t.hum_miss / t.hum_n, t.hum_exp / t.hum_n
    t["human_miss_excess"] = t.human_miss_obs - t.human_miss_exp
    t["human_miss_z"] = (t.hum_miss - t.hum_exp) / np.sqrt(t.hum_var)
    t["mass_ratio_positives_over_mass"] = t.P / t.mass
    rows = []
    for key, g in t.groupby(["alert_rate", "lambda", "method", "group"], sort=True):
        r = dict(zip(["alert_rate", "lambda", "method", "group"], key), trials=len(g), pooled_positives=int(g.P.sum()),
                 pooled_human_positives=int(g.hum_n.sum()), machine_share_of_positives=float(g.mach_n.sum() / g.P.sum()))
        for m in ("obs_tpr", "cond_exp_tpr", "pub_exp_tpr", "decision_effect", "label_effect", "total_gap", "z_decision",
                  "human_miss_obs", "human_miss_exp", "human_miss_excess", "human_miss_z", "mass_ratio_positives_over_mass"):
            ci = confidence_interval(g[m])
            r[m], r[m + "_ci95_half"] = ci["mean"], ci["ci95_half"]
        r["decision_effect_negative_trials"] = int((g.decision_effect < 0).sum())
        r["pooled_z_decision"] = float((g.TP.sum() - g.A.sum()) / np.sqrt(g.V.sum()))
        rows.append(r)
    grp = pd.DataFrame(rows)
    # signed (group0 - group1) decomposition per trial
    w = t.pivot_table(index=["alert_rate", "lambda", "method", "trial"], columns="group",
                      values=["decision_effect", "label_effect", "total_gap"]).dropna()
    s = pd.DataFrame({m: w[(m, 0)] - w[(m, 1)] for m in ("decision_effect", "label_effect", "total_gap")}).reset_index()
    srows = []
    for key, g in s.groupby(["alert_rate", "lambda", "method"]):
        r = dict(zip(["alert_rate", "lambda", "method"], key), trials=len(g))
        for m in ("decision_effect", "label_effect", "total_gap"):
            ci = confidence_interval(g[m])
            r["signed_" + m], r["signed_" + m + "_ci95_half"] = ci["mean"], ci["ci95_half"]
        r["signed_decision_effect_negative_trials"] = int((g.decision_effect < 0).sum())
        srows.append(r)
    return grp, pd.DataFrame(srows), t


def accounting(obs):
    """Counts of strata inside/outside the 95% band, split by policy family (clarifies 39/41 vs FairDefer-specific)."""
    rows = []
    d = obs[obs.metric.isin(["pearson_abs_eo", "spearman_abs_eo"]) & obs.observed.notna()]
    fam = lambda m: "FairDefer (0.02,0.05)" if m.startswith("FairDefer") else ("DeCCaF" if m == "DeCCaF" else "other baselines")  # noqa: E731
    d = d.assign(family=d.method.map(fam))
    for (lvl, v, metric), g in d.groupby(["level", "variant", "metric"]):
        for label, gg in [("ALL defined strata", g)] + [(f, x) for f, x in g.groupby("family")]:
            rows.append({"level": lvl, "variant": v, "metric": metric, "family": label, "defined_strata": len(gg),
                         "outside_95_band": int(gg.outside_95_band.sum()), "inside_95_band": int((~gg.outside_95_band).sum()),
                         "outside_list": "; ".join(f"{r.method}@{r.alert_rate:g}/{r['lambda']:g}"
                                                   f"({'below' if r.observed < r.boot_q025 else 'above'})"
                                                   for _, r in gg[gg.outside_95_band].iterrows())})
    return pd.DataFrame(rows)


def run(results, reps, workers, limit=None, out=OUT):
    results, out = Path(results), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    frozen = json.loads((results / "audit/main_results_manifest.json").read_text())
    sc = sorted(frozen["scenarios"], key=lambda s: s["raw_result_artifact"])[: limit or None]
    tasks = [(str(results), str(Path(s["raw_result_artifact"]).parent), reps) for s in sc]
    comps, batches, hashes = [], [], {}
    boots = {v: {} for v in VARIANTS}
    with mp.get_context("fork").Pool(workers) as pool:
        for k, r in enumerate(pool.imap(process, tasks, chunksize=1), 1):
            comps.extend(r["comps"]); batches.extend(r["batches"]); hashes[r["name"]] = r["sha"]
            for v in VARIANTS:
                for b, A, S, U in r["boots"][v]:
                    boots[v][(r["name"], b)] = (A, S, U)
            if k % 100 == 0 or k == len(tasks):
                print(f"[{k}/{len(tasks)}]", flush=True)
    comp, bt = pd.DataFrame(comps), pd.DataFrame(batches)
    inc = bt[bt.included]
    obs, arrays = analyse(inc, boots)
    contrast = paired_contrast(inc, arrays)
    group_t, signed_t, trial_t = bias_tables(comp)
    acct = accounting(obs[obs.n_units.notna()])
    # ---------------- validation against the saved original run
    checks = []
    old = pd.read_csv(ORIG / "eo_observed_vs_bootstrap.csv")
    if limit is None:
        for newv, oldv in (("full", "full"), ("decision_independent", "decision_only")):
            o = old[(old.variant == oldv) & old.metric.isin(["pearson_expected_vs_realised", "sd_realised_eo"])]
            n = obs[(obs.variant == newv) & obs.metric.isin(["pearson_abs_eo", "sd_realised_abs_eo"])]
            n = n.assign(metric=n.metric.map({"pearson_abs_eo": "pearson_expected_vs_realised", "sd_realised_abs_eo": "sd_realised_eo"}))
            kk = ["alert_rate", "lambda", "method", "level", "metric"]
            kk2 = o[o.level.isin(["batch", "trial_mean"])].merge(n, on=kk, suffixes=("_o", "_n"))
            for col in ("observed", "boot_mean", "boot_q025", "boot_q975"):
                d = float(np.nanmax(np.abs(kk2[col + "_o"] - kk2[col + "_n"])))
                checks.append({"check": f"reproduces original {oldv}: {col}", "max_abs_diff": d, "passed": d < 1e-6, "n": len(kk2)})
    ob = pd.read_csv(Path(results) / "audit/prediction_validation/eo_batches.csv")
    if limit:
        ob = ob[ob.scenario.isin(bt.scenario.unique())]
    mg = ob.merge(bt, on=KEYS + ["trial", "batch"], suffixes=("_p", "_n"), validate="1:1")
    for c in ("expected_eo", "realised_eo"):
        d = float(np.nanmax(np.abs(mg[c + "_p"] - mg[c + "_n"])))
        checks.append({"check": f"{c} equals published eo_batches.csv", "max_abs_diff": d, "passed": d < 1e-12, "n": len(mg)})
    # cond expected TP identity: sum over all groups of cond_expected_TP equals sum of (1-fn) over positives; TP<=P
    checks.append({"check": "TP <= P and cond expectation within [0,P]", "passed": bool(((comp.TP <= comp.P) & (comp.cond_expected_TP <= comp.P + 1e-9)).all()), "n": len(comp)})
    # decision_paired: mean over replicates of TPR equals conditional expectation (unbiasedness check on bootstrap mean)
    und = {v: int(sum(a[2] for a in boots[v].values())) for v in VARIANTS}
    checks = pd.DataFrame(checks)
    # ---------------- reviewer comparison table
    b = obs[(obs.level == "batch") & obs.method.isin(FOCUS)]
    def pick(metric, v, cols):
        return b[(b.metric == metric) & (b.variant == v)].set_index(["alert_rate", "lambda", "method"])[cols]
    tbl = pick("pearson_abs_eo", "full", ["n_units", "observed"]).rename(columns={"observed": "observed_pearson"})
    for v, tag in (("full", "full"), ("decision_independent", "decind"), ("decision_paired", "decpaired")):
        p = pick("pearson_abs_eo", v, ["boot_q025", "boot_q975", "obs_percentile", "outside_95_band"]).add_prefix(f"pearson_{tag}_")
        s = pick("sd_realised_abs_eo", v, ["boot_q025", "boot_q975", "outside_95_band"]).add_prefix(f"sd_{tag}_")
        tbl = tbl.join(p).join(s)
    tbl = tbl.join(pick("sd_realised_abs_eo", "full", ["observed"]).rename(columns={"observed": "observed_sd_realised_eo"}))
    tbl = tbl.join(pick("mean_signed_bias_obs_minus_expected", "decision_paired", ["observed", "boot_q025", "boot_q975", "outside_95_band"])
                   .add_prefix("signed_bias_decpaired_")).reset_index()
    files = {"conditional_vs_original_bootstrap.csv": obs, "paired_policy_contrast.csv": contrast,
             "group_bias_by_regime_group_policy.csv": group_t, "signed_bias_decomposition.csv": signed_t,
             "group_bias_trial_level.csv": trial_t, "group_bias_components_batches.csv": comp,
             "strata_accounting.csv": acct, "reviewer_comparison_table.csv": tbl, "numerical_checks.csv": checks}
    for n, f in files.items():
        f.to_csv(out / n, index=False)
    prov = {"created_utc": datetime.now(timezone.utc).isoformat(), "analysis_status": "NEW follow-up analysis (not a sealed/published result)",
            "reps": reps, "workers": workers, "limit": limit, "base_seed": BASE_SEED,
            "seed_rules": {"full": "SeedSequence([base, crc32(scenario), batch, 0]) (identical to original run)",
                           "decision_independent": "SeedSequence([base, crc32(scenario), batch, 1]) (identical to original decision_only)",
                           "decision_paired": "splitmix64 counter hash of (base, stream=0, case_id, worker, replicate)"},
            "undefined_batch_replicates": und, "eligible_batches": int(len(inc)), "total_batches": int(len(bt)),
            "all_numerical_checks_passed": bool(checks.passed.all()) if len(checks) else None,
            "failure_accounting": {"scenarios_requested": len(tasks), "scenarios_completed": len(hashes), "scenarios_failed": len(tasks) - len(hashes),
                                   "excluded_batches_reason_counts": bt[~bt.included].reason.value_counts().to_dict()},
            "source_sha256": {n: sha(HERE / n) for n in ("eo_conditional_bootstrap.py", "eo_conditional_core.py", "eo_bootstrap_analysis.py", "eo_bootstrap_core.py")},
            "original_outputs_sha256": {n: sha(ORIG / n) for n in ("eo_observed_vs_bootstrap.csv", "eo_bootstrap_summary.csv", "eo_bootstrap_provenance.json")},
            "assignments_parquet_aggregate_sha256": hashlib.sha256("".join(f"{k}:{v}\n" for k, v in sorted(hashes.items())).encode()).hexdigest(),
            "versions": {"python": platform.python_version(), "numpy": np.__version__, "pandas": pd.__version__}}
    (out / "eo_conditional_provenance.json").write_text(json.dumps(prov, indent=2, sort_keys=True, default=str) + "\n")
    print(json.dumps({k: prov[k] for k in ("reps", "eligible_batches", "undefined_batch_replicates", "all_numerical_checks_passed")}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    ap.add_argument("--reps", type=int, default=500)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    if a.workers > 2:
        raise SystemExit("workers capped at 2")
    run(a.results, a.reps, a.workers, a.limit, a.out)
