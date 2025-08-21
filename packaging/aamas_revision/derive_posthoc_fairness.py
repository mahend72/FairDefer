"""Post-hoc paired fairness differences (FairDefer minus DeCCaF) from frozen main trial.csv files.

Read-only on sealed evidence; no models/routers are called. Pairing is the predefined
(trial, regime) pairing. Student-t CIs over the 25 trial-level paired differences.
"""
import hashlib, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

ROOT = Path('results/baf_corrected'); OUT = Path('packaging/aamas_revision/derived/fairness_paired')
SEAL = '2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    man = ROOT/'submission_evidence_manifest.json'; assert sha(man) == SEAL
    art = json.loads(man.read_text())['artifact_sha256']
    inputs = {}
    def read(trial, ar, lam, method):
        p = ROOT/'raw/main'/f't{trial:02d}_ar{ar}_l{lam}_j25_age_balanced_n1000_{method}'/'trial.csv'
        rel = p.relative_to(ROOT).as_posix(); assert art[rel] == sha(p), rel; inputs[rel] = art[rel]
        df = pd.read_csv(p); assert len(df) == 1
        return df.iloc[0]
    rows = []
    for ar in (.05, .15):
        for lam in (.0114, .057, .285):
            for t in range(25):
                d = read(t, ar, lam, 'DeCCaF')
                for eps in ('0.02', '0.05'):
                    f = read(t, ar, lam, f'FairDefer-{eps}')
                    ok = bool(d.complete) and bool(f.complete) and np.isfinite([d.delta_eo, f.delta_eo, d.delta_def, f.delta_def]).all()
                    rows.append(dict(alert_rate=ar, **{'lambda': lam}, epsilon_eo=eps, trial=t, valid=ok,
                        deccaf_delta_eo=d.delta_eo, fairdefer_delta_eo=f.delta_eo, diff_delta_eo=f.delta_eo-d.delta_eo,
                        deccaf_delta_def=d.delta_def, fairdefer_delta_def=f.delta_def, diff_delta_def=f.delta_def-d.delta_def))
    tr = pd.DataFrame(rows); tr.to_csv(OUT/'paired_trial_differences.csv', index=False)
    out = []
    for (ar, lam, eps), g in tr[tr.valid].groupby(['alert_rate', 'lambda', 'epsilon_eo']):
        for m in ('delta_eo', 'delta_def'):
            x = g[f'diff_{m}'].to_numpy(); n = len(x); mean = x.mean(); sd = x.std(ddof=1)
            h = stats.t.ppf(.975, n-1)*sd/np.sqrt(n)
            out.append(dict(alert_rate=ar, **{'lambda': lam}, epsilon_eo=eps, metric=m, n_valid_pairs=n,
                mean_diff=mean, sd_diff=sd, ci_low=mean-h, ci_high=mean+h, ci_excludes_zero=bool(mean-h > 0 or mean+h < 0),
                win_fraction_fairdefer_lower=float((x < 0).mean()), ties=int((x == 0).sum()),
                mean_deccaf=g[f'deccaf_{m}'].mean(), mean_fairdefer=g[f'fairdefer_{m}'].mean()))
    s = pd.DataFrame(out); s.to_csv(OUT/'paired_summary.csv', index=False)
    # LaTeX (supplement-style full table, one row per regime)
    def cell(r): 
        return f"${r.mean_diff:.4f}\\ [{r.ci_low:.4f},\\ {r.ci_high:.4f}]$"
    def wf(r): return f"{r.win_fraction_fairdefer_lower:.2f}"
    lines = []
    for (ar, lam), g in s.groupby(['alert_rate', 'lambda']):
        c = {(r.metric, r.epsilon_eo): r for r in g.itertuples()}
        lines.append((ar, lam, c))
    def tex(compact):
        body = []
        for ar, lam, c in lines:
            vals = [cell(c[(m, e)]) if compact else cell(c[(m, e)])+f" ({wf(c[(m, e)])})" for m in ('delta_eo', 'delta_def') for e in ('0.02', '0.05')]
            vals = [(v+'$^{\\ast}$') if c[(m, e)].ci_excludes_zero else v for v, (m, e) in zip(vals, [(m, e) for m in ('delta_eo', 'delta_def') for e in ('0.02', '0.05')])]
            body.append(f"{ar:g} & {lam:g} & " + " & ".join(vals) + r" \\")
        return "\n".join(body)
    (OUT/'paired_table_body_main.tex').write_text(tex(True)+"\n")
    (OUT/'paired_table_body_supplement.tex').write_text(tex(False)+"\n")
    prov = dict(scope='post-hoc derived summary of frozen main-study trial.csv; no experiment rerun', seal=SEAL,
        generator_sha256=sha(Path(__file__)), n_input_files=len(inputs), inputs_sha256=inputs,
        outputs_sha256={p.name: sha(p) for p in sorted(OUT.iterdir()) if p.name != 'provenance.json'})
    (OUT/'provenance.json').write_text(json.dumps(prov, indent=1)+'\n')
    assert sha(man) == SEAL
    pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
    print(s.drop(columns=['mean_deccaf', 'mean_fairdefer']).round(4).to_string()); print(tr.valid.value_counts())
main()
