"""Post-hoc paired DeCCaF minus OvA-Greedy realised Cost/100 from frozen main trial.csv files (read-only)."""
import hashlib, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

ROOT = Path('results/baf_corrected'); OUT = Path('packaging/aamas_revision/derived/global_vs_pointwise')
SEAL = '2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154'
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    man = ROOT/'submission_evidence_manifest.json'; assert sha(man) == SEAL
    art = json.loads(man.read_text())['artifact_sha256']; inputs = {}
    def read(t, ar, lam, m):
        p = ROOT/'raw/main'/f't{t:02d}_ar{ar}_l{lam}_j25_age_balanced_n1000_{m}'/'trial.csv'
        rel = p.relative_to(ROOT).as_posix(); assert art[rel] == sha(p), rel; inputs[rel] = art[rel]
        df = pd.read_csv(p); assert len(df) == 1; return df.iloc[0]
    rows = []
    for ar in (.05, .15):
        for lam in (.0114, .057, .285):
            for t in range(25):
                d, o = read(t, ar, lam, 'DeCCaF'), read(t, ar, lam, 'OvA')
                assert d.seed == o.seed
                rows.append(dict(alert_rate=ar, **{'lambda': lam}, trial=t, valid=bool(d.complete and o.complete and np.isfinite([d.cost_per100, o.cost_per100]).all()),
                                 deccaf_cost=d.cost_per100, ova_cost=o.cost_per100, diff=d.cost_per100-o.cost_per100))
    tr = pd.DataFrame(rows); tr.to_csv(OUT/'paired_trial_differences.csv', index=False)
    out = []
    for (ar, lam), g in tr[tr.valid].groupby(['alert_rate', 'lambda']):
        x = g['diff'].to_numpy(); n = len(x); m, sd = x.mean(), x.std(ddof=1); h = stats.t.ppf(.975, n-1)*sd/np.sqrt(n)
        out.append(dict(alert_rate=ar, **{'lambda': lam}, n=n, mean_diff=m, sd_diff=sd, ci_low=m-h, ci_high=m+h,
                        ci_excludes_zero=bool(m-h > 0 or m+h < 0), frac_deccaf_lower=float((x < 0).mean()), ties=int((x == 0).sum())))
    s = pd.DataFrame(out); s.to_csv(OUT/'paired_summary.csv', index=False)
    (OUT/'provenance.json').write_text(json.dumps(dict(scope='post-hoc derived; frozen main trial.csv only; no rerun', seal=SEAL,
        generator_sha256=sha(Path(__file__)), inputs_sha256=inputs, outputs_sha256={p.name: sha(p) for p in sorted(OUT.iterdir()) if p.name != 'provenance.json'}), indent=1)+'\n')
    assert sha(man) == SEAL
    pd.set_option('display.width', 200); print(s.round(4).to_string()); print(tr.valid.value_counts().to_dict())
main()
