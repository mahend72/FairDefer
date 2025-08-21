"""Post-hoc HEM-FN/FP diagnostics and capacity utilisation from frozen artifacts only.

HEM-FN target: human miss (decision 0) on fraud (y=1) alerts, per human expert; HEM-FP target:
false alarm (decision 1) on legitimate (y=0) alerts. Predictions are the frozen held-out `fn`/`fp`
columns of test_inputs.joblib (column 0 = automation, excluded). No model is fitted or called.
Records repeat the same fixed BAF test cases across trials/regimes -> descriptive only, no p-values.
"""
import hashlib, json
from pathlib import Path
import joblib, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from fairdefer.groups import protected_groups

ROOT = Path('results/baf_corrected'); P = Path('packaging/aamas_revision/derived')
SEAL = '2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def ece(y, p, bins=10):  # equal-width, 10 bins (same family as risk-calibration ECE; see note)
    idx = np.minimum((p*bins).astype(int), bins-1); e = 0.
    for b in range(bins):
        m = idx == b
        if m.any(): e += m.mean()*abs(y[m].mean()-p[m].mean())
    return e

def main():
    man = ROOT/'submission_evidence_manifest.json'; assert sha(man) == SEAL
    art = json.loads(man.read_text())['artifact_sha256']
    inputs = {}
    def verify(p):
        rel = p.relative_to(ROOT).as_posix(); assert art[rel] == sha(p), rel; inputs[rel] = art[rel]
    rows = []
    for t in range(25):
        for ar in (.05, .15):
            for lam in (.0114, .057, .285):
                f = ROOT/'models'/f't{t:02d}_ar{ar}_l{lam}_j25'/'test_inputs.joblib'; verify(f)
                b = joblib.load(f); y = np.asarray(b['y_eval']); d = np.asarray(b['decisions_eval'])[:, 1:]
                g = protected_groups(b['X'], 'age', 50, 0)
                for head, cls, pred, tgt in (('HEM-FN', 1, np.asarray(b['fn'])[:, 1:], d == 0), ('HEM-FP', 0, np.asarray(b['fp'])[:, 1:], d == 1)):
                    for grp in ('all', 0, 1):
                        m = (y == cls) & (np.ones(len(y), bool) if grp == 'all' else g == grp)
                        pp, tt = pred[m].ravel(), tgt[m].ravel().astype(float)  # pooled over the 25 experts
                        rows.append(dict(trial=t, alert_rate=ar, **{'lambda': lam}, head=head, group=grp, n_cases=int(m.sum()),
                            n_pairs=len(tt), mean_pred=pp.mean(), mean_target=tt.mean(), brier=np.mean((pp-tt)**2), ece=ece(tt, pp),
                            auroc=roc_auc_score(tt, pp) if 0 < tt.sum() < len(tt) else np.nan))
    r = pd.DataFrame(rows); r.to_csv(P/'hem_diagnostics/hem_per_trial_regime.csv', index=False)
    agg = lambda g: pd.Series(dict(n_records=len(g), brier_median=g.brier.median(), brier_q25=g.brier.quantile(.25), brier_q75=g.brier.quantile(.75),
        ece_median=g.ece.median(), ece_q25=g.ece.quantile(.25), ece_q75=g.ece.quantile(.75),
        auroc_median=g.auroc.median(), auroc_q25=g.auroc.quantile(.25), auroc_q75=g.auroc.quantile(.75),
        mean_pred_median=g.mean_pred.median(), mean_target_median=g.mean_target.median(), min_cases=g.n_cases.min()))
    s = r.groupby(['head', 'group']).apply(agg, include_groups=False).reset_index(); s.to_csv(P/'hem_diagnostics/hem_summary_overall.csv', index=False)
    sr = r[r.group == 'all'].groupby(['head', 'alert_rate', 'lambda']).apply(agg, include_groups=False).reset_index(); sr.to_csv(P/'hem_diagnostics/hem_summary_by_regime.csv', index=False)

    # ---- capacity utilisation (successful main routing records only)
    cap = []
    for ar in (.05, .15):
        for lam in (.0114, .057, .285):
            for t in range(25):
                for meth in ('DeCCaF', 'FairDefer-0.02', 'FairDefer-0.05'):
                    d = ROOT/'raw/main'/f't{t:02d}_ar{ar}_l{lam}_j25_age_balanced_n1000_{meth}'
                    for n in ('assignments.parquet', 'solver.json', 'batches.csv', 'trial.csv'): verify(d/n)
                    a = pd.read_parquet(d/'assignments.parquet'); sj = json.loads((d/'solver.json').read_text()); bt = pd.read_csv(d/'batches.csv')
                    assert pd.read_csv(d/'trial.csv').complete.iloc[0]
                    ok = set(bt[bt.feasible == True].batch)
                    for rec in sj:
                        if rec['batch'] not in ok: continue
                        H = np.asarray(rec['capacities']); w = a[a.batch == rec['batch']].worker.to_numpy()
                        cnt = np.bincount(w[w > 0]-1, minlength=len(H)); assert len(cnt) == len(H) and (cnt <= H).all()
                        pos = H > 0
                        cap.append(dict(method=meth, alert_rate=ar, **{'lambda': lam}, trial=t, batch=rec['batch'], n=len(w), human_capacity=int(H.sum()),
                            human_assigned=int(cnt.sum()), total_utilisation=cnt.sum()/H.sum(), max_expert_utilisation=(cnt[pos]/H[pos]).max(),
                            frac_experts_at_capacity=float((cnt[pos] == H[pos]).mean()), any_expert_at_capacity=bool((cnt[pos] == H[pos]).any())))
    c = pd.DataFrame(cap); c.to_csv(P/'capacity_utilisation/capacity_batch_level.csv', index=False)
    q = lambda x, k: x.quantile(k)
    def cs(g): return pd.Series(dict(n_batches=len(g), frac_batches_any_at_capacity=g.any_expert_at_capacity.mean(),
        total_util_median=g.total_utilisation.median(), total_util_q25=q(g.total_utilisation, .25), total_util_q75=q(g.total_utilisation, .75),
        max_util_median=g.max_expert_utilisation.median(), max_util_q25=q(g.max_expert_utilisation, .25), max_util_q75=q(g.max_expert_utilisation, .75),
        frac_experts_at_cap_mean=g.frac_experts_at_capacity.mean(), frac_experts_at_cap_median=g.frac_experts_at_capacity.median()))
    cs_all = c.groupby('method').apply(cs, include_groups=False).reset_index(); cs_all.to_csv(P/'capacity_utilisation/capacity_summary_by_method.csv', index=False)
    cs_reg = c.groupby(['method', 'alert_rate', 'lambda']).apply(cs, include_groups=False).reset_index(); cs_reg.to_csv(P/'capacity_utilisation/capacity_summary_by_regime.csv', index=False)
    pd.concat([cs(c).to_frame().T.assign(method='all three')]).to_csv(P/'capacity_utilisation/capacity_summary_pooled.csv', index=False)
    for sub, extra in (('hem_diagnostics', {}), ('capacity_utilisation', {})):
        pass
    prov = dict(scope='post-hoc derived diagnostics from frozen artifacts; no experiment rerun, no retraining', seal=SEAL,
                generator_sha256=sha(Path(__file__)), n_input_files=len(inputs), inputs_sha256=inputs)
    for sub in ('hem_diagnostics', 'capacity_utilisation'):
        pr = dict(prov, outputs_sha256={p.name: sha(p) for p in sorted((P/sub).iterdir()) if p.name != 'provenance.json'})
        if sub == 'hem_diagnostics': pr['inputs_sha256'] = {k: v for k, v in inputs.items() if k.startswith('models/')}
        else: pr['inputs_sha256'] = {k: v for k, v in inputs.items() if k.startswith('raw/')}
        (P/sub/'provenance.json').write_text(json.dumps(pr, indent=1)+'\n')
    assert sha(man) == SEAL
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)
    print(s.round(4).to_string()); print(sr.round(4).to_string()); print(cs_all.round(4).to_string()); print(cs_reg.round(4).to_string()); print(len(c))
main()
