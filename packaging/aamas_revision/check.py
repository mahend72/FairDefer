"""Read-only checks for the revised, compact AAMAS presentation of sealed evidence."""
import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path('scripts').resolve()))
from submission_consistency import check as existing_check

ROOT = Path('results/baf_corrected')
HERE = Path('packaging/aamas_revision')

def main(manuscript=Path('AAMAS-manuscript.tex'), receipt=HERE/'qa.json'):
    source=manuscript.read_text()
    active=re.sub(r'(?<!\\)%[^\n]*','',source)
    issues=[]
    seal=hashlib.sha256((ROOT/'submission_evidence_manifest.json').read_bytes()).hexdigest()
    assert seal=='2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154'
    provenance=json.loads((HERE/'derived/provenance.json').read_text())
    for path,expected in provenance['outputs_sha256'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==expected,path
    summary=pd.read_csv(ROOT/'submission/processed/summary.csv')
    main=summary[summary.experiment=='main']
    methods=['FR','OC','Random','OvA','DeCCaF','WorkerRates','FairDefer-0.02','FairDefer-0.05']
    blocks=re.findall(r'\\begin\{tabular\}.*?\\end\{tabular\}',active,re.S)
    checked=0
    paired=pd.read_csv(HERE/'derived/fairness_paired/paired_summary.csv')
    for block in blocks:
        for row in block.split('\\\\'):
            row=re.sub(r'\\(?:toprule|midrule|bottomrule)','',row).strip()
            cells=row.split('&')
            if len(cells)==6 and re.fullmatch(r'[\d.]+\s*',cells[0]):
                # Paired-difference table: compare displayed mean/CI with derived paired summary.
                ar,lam=map(float,cells[:2])
                for (metric,eps),cell in zip([(m,e) for m in ('delta_eo','delta_def') for e in (0.02,0.05)],cells[2:]):
                    rec=paired[(paired.alert_rate==ar)&(paired['lambda']==lam)&(paired.epsilon_eo==eps)&(paired.metric==metric)]
                    assert len(rec)==1 and int(rec.iloc[0].n_valid_pairs)==25
                    rec=rec.iloc[0]
                    numbers=re.findall(r'-?\d+\.\d+',cell)
                    assert numbers==[f'{rec.mean_diff:.4f}',f'{rec.ci_low:.4f}',f'{rec.ci_high:.4f}'],(ar,lam,metric,eps)
                    assert ('^{\\ast}' in cell)==bool(rec.ci_excludes_zero)
                    checked+=3
                continue
            if len(cells) not in [5,10] or not re.fullmatch(r'[\d.]+\s*',cells[0]):continue
            ar,lam=map(float,cells[:2])
            def value(method,metric):
                record=main[(main.alert_rate==ar)&(main['lambda']==lam)&(main.method==method)]
                assert len(record)==1
                return f'{record.iloc[0][metric]:.4f}'
            if len(cells)==10:
                for method,cell in zip(methods,cells[2:]):
                    numbers=re.findall(r'\d+\.\d+',cell)
                    assert numbers==[value(method,'cost_per100_mean'),value(method,'cost_per100_ci95_half')],(ar,lam,method)
                    checked+=2
            else:
                for metric,cell in zip(['cost_per100_mean','delta_eo_mean','delta_def_mean'],cells[2:]):
                    numbers=[f'{float(n):.4f}' for n in cell.strip().split('/')]
                    assert numbers==[value(m,metric) for m in ['DeCCaF','FairDefer-0.02','FairDefer-0.05']]
                    checked+=3
    assert checked==96+72,checked
    # Frozen-evidence post-hoc derived analyses: verify their own provenance hashes, then prose claims.
    for sub in ('fairness_paired','hem_diagnostics','capacity_utilisation'):
        prov=json.loads((HERE/'derived'/sub/'provenance.json').read_text())
        assert prov['seal']==seal
        for name,expected in prov['outputs_sha256'].items():
            assert hashlib.sha256((HERE/'derived'/sub/name).read_bytes()).hexdigest()==expected,(sub,name)
    assert len(paired)==24 and (paired.n_valid_pairs==25).all()
    ex=paired[paired.metric=='delta_eo']; de=paired[paired.metric=='delta_def']
    assert ex.groupby('epsilon_eo').ci_excludes_zero.sum().to_dict()=={0.02:5,0.05:4}
    assert de.ci_excludes_zero.all() and (de.mean_diff<0).all()
    assert (ex[ex.epsilon_eo==0.02].mean_diff<0).all() and (ex[ex.epsilon_eo==0.05].mean_diff<0).sum()==5
    hem=pd.read_csv(HERE/'derived/hem_diagnostics/hem_summary_overall.csv'); hem=hem[hem.group.astype(str)=='all'].set_index('head')
    for key,fmt in [(('HEM-FN','ece_median'),'{:.3f}'),(('HEM-FP','ece_median'),'{:.3f}'),(('HEM-FN','auroc_median'),'{:.2f}'),(('HEM-FP','auroc_median'),'{:.2f}')]:
        assert fmt.format(hem.loc[key[0],key[1]]) in source,key
    cap=pd.read_csv(HERE/'derived/capacity_utilisation/capacity_batch_level.csv')
    assert len(cap)==3930 and f'{100*cap.any_expert_at_capacity.mean():.1f}\\%' in source
    assert f'{100*cap.total_utilisation.median():.1f}\\%' in source and '3{,}930' in source
    labels=Counter(re.findall(r'\\label\{([^}]+)\}',active))
    assert all(n==1 for n in labels.values()) and labels['sec:eo_reliability_short']==1
    refs=set(re.findall(r'\\(?:ref|eqref)\{([^}]+)\}',active))
    assert refs<=labels.keys()
    cites=set(k.strip() for part in re.findall(r'\\cite\w*\{([^}]+)\}',active) for k in part.split(','))
    entries=re.findall(r'@\w+\s*\{\s*([^,]+),',Path('aamas_refs.bib').read_text())
    assert cites<=set(entries) and len(entries)==len(set(entries))
    for stale in ['pfrommer2024workload','alves2024deccaf','uncertaintyaware2024collab','IJCAI','ijcai',
                  'sensitivity to $(\\delta,m)$','TODO','Camelot','Pendragon','Nimue']:
        assert stale not in source,stale
    assert source.count('no sensitivity claim is made')==1
    full=pd.read_csv(ROOT/'submission/figures/eo_scatter_source.csv')
    expected=full[full.method.isin(['FairDefer-0.02','FairDefer-0.05']) & full.included].reset_index(drop=True)
    derived=pd.read_csv(HERE/'derived/eo_fairdefer_source.csv')
    pd.testing.assert_frame_equal(derived,expected,check_exact=False,atol=1e-15,rtol=1e-15)
    assert len(derived)==2554 and int(full.included.sum())==10216 and int((~full.included).sum())==264
    corr=pd.read_csv(ROOT/'submission/processed/eo_correlations.csv')
    corr=corr[corr.method.isin(['FairDefer-0.02','FairDefer-0.05'])]
    assert len(corr)==12 and int(corr.n.sum())==2554
    for x in [corr.pearson.min(),corr.pearson.max(),corr.spearman.min(),corr.spearman.max()]:
        assert f'{x:.4f}' in source
    expert=pd.read_csv(HERE/'derived/expert_heterogeneity.csv')
    pools=pd.read_csv(HERE/'derived/expert_pool_summary.csv')
    assert len(expert)==3750 and len(pools)==150
    for x in [expert.tpr.min(),expert.tpr.max(),expert.fpr.min(),expert.fpr.max()]:
        assert f'{x:.4f}' in source
    assert f'{100*pools.mean_pairwise_disagreement.median():.2f}\\%' in source
    # Also check the empirical prose against the sealed fact registry rather
    # than trusting manually copied values. Formatting/rounding is explicit.
    facts=json.loads((ROOT/'submission/processed/prose_facts.json').read_text())
    prose=re.sub(r'\\begin\{table\*?\}.*?\\end\{table\*?\}', '', active, flags=re.S)
    for key in ['TestCases','TestFrauds','DatasetCases','DatasetFrauds','EOEligible','EOExcluded',
                'Solves','Optimal','Feasible','Unknown','ScalingOptimal','ScalingFeasible']:
        assert f"{facts[key]['value']:,.0f}" in prose,key
    for key in ['TestPrevalence','AlertLowMin','AlertLowMax','AlertHighMin','AlertHighMax',
                'WinMinTight','WinMaxTight','CostDiffMinTight','CostDiffMaxTight',
                'CostDiffMinLoose','CostDiffMaxLoose','LargeMedian']:
        assert facts[key]['rendered'] in prose,key
    for key in ['RelativeDiffMinTight','RelativeDiffMaxTight','RelativeDiffMinLoose','RelativeDiffMaxLoose']:
        assert f"{facts[key]['value']:.2f}" in prose,key
    cal=pd.read_csv(ROOT/'submission/processed/calibration_summary.csv')
    for group in [0,1]:
        selected=cal[(cal.grouping=='age') & (cal.scope=='all_test') & (cal.group==group)]
        assert len(selected)==6
        for metric in ['ece_mean','brier_mean']:
            for value in [selected[metric].min(),selected[metric].max()]:
                assert f'{value:.4f}' in prose,(group,metric)
    replay=existing_check(ROOT)
    assert replay['passed'],replay['issues']
    # The AAMAS document embeds compact tables instead of inputting the old
    # full-study narrative. Replay all sealed aggregates above, then verify
    # the actual 150 displayed values, figure data and actual source labels.
    # Never append unreferenced results.tex (which creates fictitious label
    # collisions). Retain the original stale-claim and fact-macro safeguards.
    for phrase in ('closely tracks realised EO','gives the lowest cost in every setting',
                   'fig2.png','only a modest increase','frontier exhibits','month 8','months 4--6'):
        assert phrase.lower() not in active.lower(),phrase
    defined=set(re.findall(r'\\newcommand\{\\(FD[A-Za-z]+)\}',
                          (ROOT/'submission/facts.tex').read_text()))
    used=set(re.findall(r'\\(FD[A-Za-z]+)',active))
    assert used<=defined
    result=dict(aamas_revision_checks_passed=True,submission_manifest_sha256=seal,
                numeric_table_cells_checked=checked,matching_citations=len(cites),duplicate_labels=0,
                eo_eligible_all=10216,eo_excluded_all=264,eo_eligible_fairdefer=len(derived),
                original_aggregate_replay=replay,aamas_manuscript_checker_passed=True,
                checker_contract='All original derived-output protections retained; current embedded AAMAS tables compared directly to sealed evidence; only actual document labels checked. Sealed legacy checker retained unchanged for provenance.',
                empirical_prose_source_checks_passed=True,
                manuscript_sha256=hashlib.sha256(manuscript.read_bytes()).hexdigest())
    receipt.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--manuscript',type=Path,default=Path('AAMAS-manuscript.tex'))
    parser.add_argument('--receipt',type=Path,default=HERE/'qa.json')
    args=parser.parse_args()
    main(args.manuscript,args.receipt)
