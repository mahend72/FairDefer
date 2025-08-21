"""Post-hoc descriptive packaging only: read frozen outputs; never call models/routers.

Run from repository root. Outputs are separate from all sealed study directories.
Heterogeneity is measured on each of the 150 main trial/regime alert populations,
using every stored human decision, not selectively assigned cases. Repeated BAF
cases across regimes are not independent samples. No significance tests are used.
"""
import hashlib
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path('results/baf_corrected')
OUT = Path('packaging/aamas_revision/derived')
SEAL = '2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    manifest = ROOT/'submission_evidence_manifest.json'
    assert sha(manifest) == SEAL
    sealed = json.loads(manifest.read_text())
    inputs = {}
    def verify(path):
        name = path.relative_to(ROOT).as_posix()
        actual = sha(path)
        expected = sealed['artifact_sha256'].get(name)
        assert expected == actual, (name, expected, actual)
        inputs[str(path)] = actual
        return actual

    OUT.mkdir(parents=True, exist_ok=True)
    rows, pools = [], []
    for trial in range(25):
        for ar in (.05, .15):
            for lam in (.0114, .057, .285):
                path = ROOT/'models'/f't{trial:02d}_ar{ar}_l{lam}_j25'/'test_inputs.joblib'
                verify(path)
                bundle = joblib.load(path)
                y = np.asarray(bundle['y_eval'])
                d = np.asarray(bundle['decisions_eval'])[:, 1:]
                assert d.shape == (len(y), 25) and set(np.unique(d)) <= {0,1}
                pos, neg = y == 1, y == 0
                assert pos.any() and neg.any()
                tpr, fpr = d[pos].mean(0), d[neg].mean(0)
                acc = (d == y[:,None]).mean(0)
                cost = 100*((pos[:,None] & (d == 0)) + lam*(neg[:,None] & (d == 1))).mean(0)
                # For each case k positive opinions disagree with 25-k negative
                # opinions: k*(25-k) unordered pairs out of choose(25,2)=300.
                k = d.sum(1)
                disagreement = float(np.mean(k*(25-k)/300))
                base = dict(trial=trial, seed=bundle['seed'], alert_rate=ar,
                            **{'lambda':lam}, cases=len(y), positives=int(pos.sum()),
                            negatives=int(neg.sum()), source=str(path))
                for i in range(25):
                    rows.append(dict(base, expert=i+1, tpr=tpr[i], fpr=fpr[i],
                                     accuracy=acc[i], realised_cost_per100=cost[i]))
                pools.append(dict(base, tpr_min=min(tpr),tpr_max=max(tpr),
                                  fpr_min=min(fpr),fpr_max=max(fpr),
                                  tpr_span=np.ptp(tpr),fpr_span=np.ptp(fpr),
                                  mean_pairwise_disagreement=disagreement))
    experts, pool = pd.DataFrame(rows), pd.DataFrame(pools)
    experts.to_csv(OUT/'expert_heterogeneity.csv',index=False)
    pool.to_csv(OUT/'expert_pool_summary.csv',index=False)
    summary = {'scope':'post-hoc descriptive summary of retained decisions, not a new experiment',
               'population':'25 humans on each of 150 main trial/regime alerted test populations',
               'pool_n':len(pool),'expert_population_records':len(experts),
               'tpr_range':[experts.tpr.min(),experts.tpr.max()],
               'fpr_range':[experts.fpr.min(),experts.fpr.max()],
               'accuracy_range':[experts.accuracy.min(),experts.accuracy.max()],
               'cost_per100_range':[experts.realised_cost_per100.min(),experts.realised_cost_per100.max()],
               'median_within_pool_tpr_span':pool.tpr_span.median(),
               'median_within_pool_fpr_span':pool.fpr_span.median(),
               'median_pool_mean_pairwise_disagreement':pool.mean_pairwise_disagreement.median(),
               'pool_mean_pairwise_disagreement_range':[pool.mean_pairwise_disagreement.min(),pool.mean_pairwise_disagreement.max()],
               'disagreement_definition':'Each pool: mean across all unordered human pairs and all its alerted cases; reported median across 150 pools. No IID inference.'}

    csv = ROOT/'submission/figures/eo_scatter_source.csv'
    verify(csv)
    eo = pd.read_csv(csv)
    methods = ['FairDefer-0.02','FairDefer-0.05']
    fd = eo[eo.method.isin(methods) & eo.included].copy()
    assert len(fd) == 2554 and eo.included.sum() == 10216 and (~eo.included).sum() == 264
    assert fd[['expected_eo','realised_eo']].notna().all().all()
    fd.to_csv(OUT/'eo_fairdefer_source.csv',index=False)
    summary['eo'] = {'all_eligible':int(eo.included.sum()),'all_excluded':int((~eo.included).sum()),
                     'fairdefer_eligible':len(fd),'strata_n':fd.groupby(['alert_rate','lambda','method']).ngroups,
                     'filter':'method in {FairDefer-0.02,FairDefer-0.05} AND original included flag; no additional exclusions'}
    with plt.rc_context({'font.size':9,'axes.labelsize':9,'axes.titlesize':9,
                         'xtick.labelsize':8,'ytick.labelsize':8,'legend.fontsize':9}):
        fig, axes = plt.subplots(2,3,figsize=(7,4.1),layout='constrained')
        for ax, ((ar,lam), data) in zip(axes.flat,fd.groupby(['alert_rate','lambda'],sort=True)):
            for method,color,marker in zip(methods,['#0072B2','#D55E00'],['o','x']):
                part = data[data.method==method]
                ax.scatter(part.expected_eo,part.realised_eo,s=9,alpha=.55,
                           color=color,marker=marker,linewidths=.45,label=method.replace('FairDefer-',r'$\epsilon_{EO} = ')+ '$')
            ax.set_title(rf'$ar={ar:g},\ \lambda={lam:g}$')
            ax.set_xlim(left=0); ax.set_ylim(bottom=0)
            ax.tick_params(pad=2)
            ax.locator_params(axis='both',nbins=4)
        for ax in axes[-1]: ax.set_xlabel('Expected EO gap')
        for ax in axes[:,0]: ax.set_ylabel('Realised EO gap')
        handles,labels=axes[0,0].get_legend_handles_labels()
        fig.legend(handles,labels,loc='outside upper center',ncol=2,frameon=False)
        fig.savefig(OUT/'eo_fairdefer.pdf',metadata={'CreationDate':None,'ModDate':None})
        plt.close(fig)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    provenance={'submission_manifest_sha256':SEAL,'source_sha256':inputs,
                'generator_sha256':sha(Path(__file__)),
                'outputs_sha256':{str(p):sha(p) for p in sorted(OUT.iterdir()) if p.name!='provenance.json'}}
    (OUT/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    assert sha(manifest)==SEAL
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    main()
