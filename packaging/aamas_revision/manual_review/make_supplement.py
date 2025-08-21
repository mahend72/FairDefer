"""Build anonymous supporting material from a finite allowlist; never run experiments."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile

import pandas as pd
import pymupdf as fitz

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=HERE/'supplement'
EVIDENCE=ROOT/'results/baf_corrected'
SEAL='2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154'
# Positive file allowlist. No directory is copied or zipped recursively.
CSV_NAMES=('summary','paired_comparisons','paired_tradeoffs','unavailable_trials',
    'calibration_summary','eo_correlations','scalability','solver_summary','slack',
    'capacity_summary','capacity_batch_summary','capacity_workloads','group_sizes',
    'completeness','monthly_counts','alert_summary','trials','solver_inventory')
DROP_COLUMNS={'source','source_artifact','artifact'}
TABLE_NAMES=('main','paired','ablation','failures','groups','capacities',
    'utilisation','calibration','eo','scalability','solver','completeness',
    'posthoc_paired','posthoc_hem','posthoc_capacity','posthoc_expert')
# Post-hoc derived summaries (read-only analyses of frozen artifacts; see derived/*/provenance.json).
POSTHOC={'fairness_paired':('paired_trial_differences','paired_summary'),
         'hem_diagnostics':('hem_per_trial_regime','hem_summary_overall','hem_summary_by_regime'),
         'capacity_utilisation':('capacity_batch_level','capacity_summary_by_method','capacity_summary_by_regime')}
POSTHOC_NAMES=tuple(n for v in POSTHOC.values() for n in v)

def sha(path):
    with open(path,'rb') as stream: return hashlib.file_digest(stream,'sha256').hexdigest()

def esc(value):
    return str(value).replace('&',r'\&').replace('_',r'\_').replace('%',r'\%').replace('#',r'\#')

def number(x,digits=4):
    return 'NA' if pd.isna(x) else f'{float(x):.{digits}f}'

def interval(row,metric):
    n=int(row[metric+'_n'])
    if pd.isna(row[metric+'_mean']): return f'NA [{n}]'
    return rf'\({number(row[metric+"_mean"])}\pm{number(row[metric+"_ci95_half"])}\) [{n}]'

def method(value):
    return esc(str(value).replace('FairDefer-0.','FD-.'))

def table(caption,headers,rows,spec=None,tight=False):
    spec=spec or ('l'*len(headers))
    return (r'\begingroup\small'+(r'\setlength{\tabcolsep}{3pt}' if tight else '')+'\n'+r'\begin{longtable}{'+spec+'}\n'+
        r'\caption{'+caption+r'}\\'+'\n'+r'\toprule'+'\n'+' & '.join(headers)+r'\\\midrule'+'\n'+
        r'\endfirsthead'+'\n'+r'\toprule'+'\n'+' & '.join(headers)+r'\\\midrule'+'\n'+
        r'\endhead'+'\n'+r'\midrule\multicolumn{'+str(len(headers))+r'}{r}{Continued on next page}\\\endfoot'+'\n'+
        r'\bottomrule\endlastfoot'+'\n'+
        '\n'.join(' & '.join(map(str,row))+r'\\' for row in rows)+
        '\n'+r'\end{longtable}\endgroup'+'\n')

def make_tables(frames):
    outputs={}
    summary=frames['summary']
    metrics=[['cost_per100','delta_eo','delta_def'],['delta_cost','delta_conc','expected_eo']]
    labels=[['Realised Cost/100','Realised EO','Deferral gap'],['Realised cost gap','Consultation gap','Expected EO']]
    for phase,groupfield in [('main',None),('ablation',None),('groups','grouping'),('capacities','capacity_regime')]:
        selected=summary[summary.experiment==phase]
        chunks=[]
        groups=selected.groupby(groupfield,sort=True) if groupfield else [('age, balanced',selected)]
        for group,df in groups:
            for ms,ls in zip(metrics,labels):
                rows=[[method(r.method),number(r.alert_rate,2),number(r['lambda'],4),
                    *[interval(r,m) for m in ms]] for _,r in df.iterrows()]
                chunks.append(table(esc(f'{phase}: {group}. Mean plus/minus 95 percent CI half-width [available n].'),
                    ['Policy','Nominal ar',r'$\lambda$',*ls],rows,'lll'+'p{1.22in}'*3))
        outputs[phase]='\n'.join(chunks)
    pairs=frames['paired_comparisons']
    rows=[[method(r.method),method(r.baseline),number(r.alert_rate,2),number(r['lambda']),
        interval(r,'cost_difference'),number(r.win_rate,2),int(r.ties)] for _,r in pairs.iterrows()]
    outputs['paired']=table('All predefined paired main cost comparisons; differences are FairDefer minus baseline.',
        ['Policy','Baseline','ar',r'$\lambda$','Cost difference [n]','Win','Ties'],rows)
    trade=frames['paired_tradeoffs']
    for ms,ls in zip([['cost_per100','delta_eo','delta_def'],['delta_cost','delta_conc','relative_cost']],
        [['Cost/100 diff.','EO diff.','Deferral diff.'],['Cost-gap diff.','Concentration diff.','Relative cost diff.']]):
        rows=[[method(r.method),method(r.baseline),number(r.alert_rate,2)+' / '+number(r['lambda']),
            *[interval(r,m+'_difference') for m in ms]] for _,r in trade.iterrows()]
        outputs['paired']+=table('Already-derived paired utility and fairness differences [n]; relative cost is a fraction.',
            ['Policy','Baseline',r'ar / $\lambda$',*ls],rows,'lll'+'p{1.20in}'*3)
    failed=frames['unavailable_trials']
    rows=[[int(r.trial),int(r.seed),method(r.method),number(r.alert_rate,2),number(r['lambda']),
           'UNKNOWN; no incumbent'] for _,r in failed.iterrows()]
    outputs['failures']=table('All five unavailable ablation trial-policy results. Full-trial metrics remain NA.',
        ['Trial','Seed','Policy','ar',r'$\lambda$','Reason'],rows)
    inv=frames['solver_inventory']
    bad=inv[(inv.experiment=='ablation') & (inv.solver_status=='UNKNOWN')]
    rows=[[esc(r.scenario.split('_')[0]),method(r.scenario.rsplit('_',1)[1]),
        re.search(r'ar([\d.]+)',r.scenario)[1],re.search(r'_l([\d.]+)',r.scenario)[1],
        int(r.batch),number(r.runtime_seconds,3)] for _,r in bad.iterrows()]
    outputs['failures']+=table('Every retained UNKNOWN batch record (zero-based trial and batch IDs). No infeasibility proof.',
        ['Trial','Policy','ar',r'$\lambda$','Batch','Seconds'],rows)
    c=frames['capacity_summary']
    rows=[[method(r.method),esc(r.capacity_regime),number(r.alert_rate,2)+' / '+number(r['lambda']),
        f'{int(r.total_capacity_min)}--{int(r.total_capacity_max)}',
        f'{int(r.worker_capacity_min)}--{int(r.worker_capacity_max)}',number(r.utilization_mean)] for _,r in c.iterrows()]
    outputs['utilisation']=table('Capacity/load statistics across retained batches; utilisation is human load / capacity.',
        ['Policy','Regime',r'ar / $\lambda$','Total capacity range','Worker cap. range','Mean utilisation'],rows)
    c=frames['calibration_summary'].fillna({'grouping':'overall','group':'all'})
    chunks=[]
    for (g,scope),df in c.groupby(['grouping','scope']):
        rows=[[number(r.alert_rate,2),number(r['lambda']),esc(r.group),
            f'{int(r.sample_n_min)}--{int(r.sample_n_max)}',interval(r,'ece'),interval(r,'brier')] for _,r in df.iterrows()]
        chunks.append(table(esc(f'Calibration: grouping {g}, scope {scope}. Mean plus/minus CI [available trials].'),
            ['ar',r'$\lambda$','Group','Cases per trial','ECE [n]','Brier [n]'],rows))
    outputs['calibration']='\n'.join(chunks)
    eo=frames['eo_correlations']
    rows=[[method(r.method),number(r.alert_rate,2),number(r['lambda']),int(r.n),int(r.excluded_batches),
        number(r.pearson),number(r.spearman)] for _,r in eo.iterrows()]
    outputs['eo']=table('Complete main EO correlation strata. NA denotes the recorded constant/insufficient-input status.',
        ['Policy','ar',r'$\lambda$','Eligible','Excluded','Pearson','Spearman'],rows)
    scale=frames['scalability']
    rows=[[int(r.batch_size),int(r.experts),int(r.routing_solves),int(r.optimal),int(r.feasible_not_proven_optimal),
        int(r.unknown_without_incumbent),int(r.infeasible),int(r.timed_out_by_runtime_rule)] for _,r in scale.iterrows()]
    outputs['scalability']=table('Full scalability grid: counts; time-limit flags are runtime based, separate from status.',
        ['$N$','$J$','Solves','Optimal','Feasible only','Unknown','Infeasible','At limit'],rows)
    rows=[[int(r.batch_size),int(r.experts),number(r.runtime_median,3),number(r.runtime_p95,3),
        number(r.gap_median),number(r.gap_max),int(r.gap_available_n)] for _,r in scale.iterrows()]
    outputs['scalability']+=table('Scalability runtime in seconds; gaps are fractions, not percentages.',
        ['$N$','$J$','Median s','p95 s','Median gap','Max gap','Gap n'],rows)
    sol=frames['solver_summary']
    rows=[[esc(r.experiment),int(r.routing_solves),int(r.optimal),int(r.feasible_not_proven_optimal),
        int(r.unknown_without_incumbent),int(r.infeasible),int(r.model_invalid),int(r.timed_out_by_runtime_rule)] for _,r in sol.iterrows()]
    outputs['solver']=table('Included solver counts. UNKNOWN is not INFEASIBLE; invalid-model counts are separate.',
        ['Phase','Solves','Optimal','Feasible only','Unknown','Infeasible','Invalid','At limit'],rows)
    rows=[[esc(r.experiment),number(r.runtime_median,3),number(r.runtime_p95,3),number(r.runtime_max,3),
        number(r.gap_median),number(r.gap_max),int(r.gap_unavailable_n)] for _,r in sol.iterrows()]
    outputs['solver']+=table('Solver runtime and gaps; unknown-incumbent gaps remain unavailable.',
        ['Phase','Median s','p95 s','Max s','Median gap','Max gap','Gap NA'],rows)
    complete=frames['completeness']
    rows=[[esc(r.phase),int(r.planned_scenarios),int(r.accounted_scenarios),int(r.complete_scenarios),int(r.failed_scenarios)] for _,r in complete.iterrows()]
    outputs['completeness']=table('Submission evidence coverage; failed observations retained in planned denominators.',
        ['Phase','Planned','Accounted','Completed','Failed'],rows)
    ps=frames['paired_summary']
    rows=[[number(r.alert_rate,2),number(r['lambda'],4),number(r.epsilon_eo,2),'EO' if r.metric=='delta_eo' else 'Def.',
        int(r.n_valid_pairs),number(r.mean_diff),number(r.sd_diff),
        f'[{number(r.ci_low)}, {number(r.ci_high)}]','yes' if r.ci_excludes_zero else 'no',
        number(r.win_fraction_fairdefer_lower,2),int(r.ties)] for _,r in ps.iterrows()]
    outputs['posthoc_paired']=table('Post-hoc paired differences, FairDefer minus DeCCaF, over the 25 predefined trials per regime. Negative favours FairDefer. Win = strictly lower disparity under FairDefer; ties counted separately. No multiplicity adjustment.',
        ['ar',r'$\lambda$','EO tol.','Metric','n pairs','Mean diff.','SD','95\\% t-CI','CI excl. 0','Win','Ties'],rows,'lllllrrlrrr')
    def med(r,k): return f'{number(r[k+"_median"],3)} [{number(r[k+"_q25"],3)}, {number(r[k+"_q75"],3)}]'
    ho=frames['hem_summary_overall']
    rows=[[r['head'],('all' if str(r.group)=='all' else (r'age $<50$' if str(r.group)=='0' else r'age $\geq50$')),int(r.min_cases),
        med(r,'brier'),med(r,'ece'),med(r,'auroc'),number(r.mean_pred_median,3),number(r.mean_target_median,3)] for _,r in ho.iterrows()]
    outputs['posthoc_hem']=table('Post-hoc HEM-FN/FP diagnostics on the frozen held-out alert populations. Median [Q1, Q3] over 150 trial--regime records (min cases = smallest per-record case count); each record pools the 25 human experts (FN: fraud alerts, target = miss; FP: legitimate alerts, target = false alarm). ECE uses 10 equal-width bins. Records reuse the same BAF test cases and are descriptive, not independent samples; no p-values.',
        ['Head','Group','Min cases','Brier','ECE','AUROC','Mean pred.','Mean target'],rows,'llrlllrr',True)
    hr=frames['hem_summary_by_regime']
    rows=[[r['head'],number(r.alert_rate,2),number(r['lambda'],4),int(r.n_records),med(r,'brier'),med(r,'ece'),med(r,'auroc')] for _,r in hr.iterrows()]
    outputs['posthoc_hem']+=table('Post-hoc HEM diagnostics by regime (all age groups); median [Q1, Q3] over 25 trials.',
        ['Head','ar',r'$\lambda$','Trials','Brier','ECE','AUROC'],rows,'lllrlll',True)
    cm=frames['capacity_summary_by_method']; cr=frames['capacity_summary_by_regime']
    def crow(r,lead):
        iqr=lambda k: f'{number(r[k+"_median"],3)} [{number(r[k+"_q25"],3)}, {number(r[k+"_q75"],3)}]'
        return [*lead,int(r.n_batches),number(100*r.frac_batches_any_at_capacity,1),iqr('total_util'),iqr('max_util'),number(r.frac_experts_at_cap_mean,3)]
    rows=[crow(r,[method(r.method)]) for _,r in cm.iterrows()]
    outputs['posthoc_capacity']=table('Post-hoc capacity binding in successful main-study routing batches (balanced capacities, age grouping). Total utilisation = assigned human cases / sum of human capacities H; max utilisation = max over experts of assigned/H; automation is not counted as capacity. Median [Q1, Q3] over batches.',
        ['Policy','Batches','\\% with any expert at capacity','Total utilisation','Max expert utilisation','Mean frac. experts at capacity'],rows,'lrrllr',True)
    rows=[crow(r,[method(r.method),number(r.alert_rate,2),number(r['lambda'],4)]) for _,r in cr.iterrows()]
    outputs['posthoc_capacity']+=table('Post-hoc capacity utilisation by operating regime; same definitions.',
        ['Policy','ar',r'$\lambda$','Batches','\\% any at cap.','Total utilisation','Max utilisation','Frac. experts at cap.'],rows,'lllrrllr',True)
    ex=frames['expert_heterogeneity']; pl=frames['expert_pool_summary']
    qs=[.05,.25,.5,.75,.95]
    rows=[['TPR (3,750 expert records)',*[number(ex.tpr.quantile(q)) for q in qs]],['FPR (3,750 expert records)',*[number(ex.fpr.quantile(q)) for q in qs]],
          ['Mean pairwise disagreement (150 pools)',*[number(pl.mean_pairwise_disagreement.quantile(q)) for q in qs]]]
    outputs['posthoc_expert']=table('Percentiles of the simulated expert populations (descriptive; not independent samples and not estimates for real review teams). Extremes remain TPR 0.1475--0.9931 and FPR 0.0082--0.7598.',
        ['Quantity','P5','P25','Median','P75','P95'],rows,'lrrrrr')
    assert set(outputs)==set(TABLE_NAMES)
    return outputs

def build(args):
    manifest_path=EVIDENCE/'submission_evidence_manifest.json'
    assert sha(manifest_path)==SEAL
    seal=json.loads(manifest_path.read_text())
    mapping=[]
    def verified(path):
        path=Path(path)
        key=str(path.relative_to(EVIDENCE)) if path.is_relative_to(EVIDENCE) else str(path.relative_to(ROOT))
        expected=seal['artifact_sha256'].get(key,seal['external_evidence_sha256'].get(key))
        assert expected and sha(path)==expected,path
        mapping.append(dict(source=str(path.relative_to(ROOT)),sha256=expected))
        return path
    for p in ['src/fairdefer/experts.py','src/fairdefer/routing.py','src/fairdefer/experiments.py','src/fairdefer/utils.py','src/fairdefer/models.py','src/fairdefer/groups.py','src/fairdefer/metrics.py','configs/manuscript.yaml']:
        verified(ROOT/p)
    OUT.mkdir(exist_ok=True)
    for sub in ['data','tables','figures']: (OUT/sub).mkdir(exist_ok=True)
    frames={}
    allow=[]
    copies=[]
    def csv_copy(name,path,verify=True):
        if verify: verified(path)
        raw=pd.read_csv(path,dtype=str,keep_default_na=False)
        columns=[c for c in raw.columns if c not in DROP_COLUMNS]
        target=f'data/{name}.csv'
        raw[columns].to_csv(OUT/target,index=False)
        pd.testing.assert_frame_equal(raw[columns],pd.read_csv(OUT/target,dtype=str,keep_default_na=False))
        allow.append(target)
        copies.append(dict(target=target,rows=len(raw),columns=columns,removed_columns=sorted(set(raw)-set(columns))))
        frames[name]=pd.read_csv(OUT/target)
    for name in CSV_NAMES: csv_copy(name,EVIDENCE/'submission/processed'/f'{name}.csv')
    csv_copy('eo_batches',EVIDENCE/'submission/figures/eo_scatter_source.csv')
    provenance=json.loads((HERE/'derived/provenance.json').read_text())
    for name in ['expert_heterogeneity','expert_pool_summary','eo_fairdefer_source']:
        path=HERE/'derived'/f'{name}.csv'
        assert sha(path)==provenance['outputs_sha256'][str(path.relative_to(ROOT))]
        mapping.append(dict(source=str(path.relative_to(ROOT)),sha256=sha(path)))
        csv_copy(name,path,False)
    for sub,names in POSTHOC.items():
        prov=json.loads((HERE/'derived'/sub/'provenance.json').read_text())
        for name in names:
            path=HERE/'derived'/sub/f'{name}.csv'
            assert sha(path)==prov['outputs_sha256'][path.name],path
            mapping.append(dict(source=str(path.relative_to(ROOT)),sha256=sha(path)))
            csv_copy(name,path,False)
    figure=HERE/'derived/eo_fairdefer.pdf'
    assert sha(figure)==provenance['outputs_sha256'][str(figure.relative_to(ROOT))]
    shutil.copy2(figure,OUT/'figures/eo_fairdefer.pdf')
    allow.append('figures/eo_fairdefer.pdf')
    for name,tex in make_tables(frames).items():
        (OUT/'tables'/f'{name}.tex').write_text(tex)
        allow.append(f'tables/{name}.tex')
    cfg=json.loads(verified(EVIDENCE/'manifest.json').read_text())
    keys=['protocol','dataset_kind','splits','seed','trials','alert_rates','lambdas','batch_size','experts',
          'capacity_regimes','groupings','age_cutoff','restricted_labels','optuna_trials','model_threads',
          'training_workers','evaluation_workers','solver','fairness','scalability']
    clean={k:cfg['config'][k] for k in keys}
    clean['submission_scope']={'included':['main','ablation','groups','capacities','scalability','EO reliability','available calibration'],
                               'omitted':['full Pareto sweep'],'omission_reason':'Computationally incomplete; excluded before evaluation for the submission deadline.'}
    (OUT/'configuration.json').write_text(json.dumps(clean,indent=2)+'\n')
    (OUT/'environment.json').write_text(json.dumps({k:cfg['environment'][k] for k in ['python','packages']},indent=2)+'\n')
    allow+=['configuration.json','environment.json']
    for name in ['ai_prompt_excerpts.txt']:
        shutil.copy2(HERE/name,OUT/name); allow.append(name)
    body=(HERE/'supplement_body.tex').read_text()
    source=r'''\documentclass[10pt,letterpaper]{article}
\usepackage[margin=0.8in]{geometry}
\usepackage{libertine,amsmath,amssymb,booktabs,longtable,graphicx}
\usepackage[hidelinks]{hyperref}
\hypersetup{pdftitle={FairDefer: Anonymous Supplementary Material},pdfauthor={},pdfsubject={},pdfkeywords={}}
\title{FairDefer: Anonymous Supplementary Material}
\author{Anonymous submission}
\date{}
\begin{document}
\maketitle
'''+body+'\n'+r'\end{document}'+'\n'
    (OUT/'supplement.tex').write_text(source); allow.append('supplement.tex')
    (OUT/'README.md').write_text('''# Anonymous FairDefer supplementary material

Read supplement.pdf first. This is additional technical detail and supporting
data, not an extended replacement main paper or a new experimental study.

The data/ CSVs contain the complete included trial results, metric summaries,
paired comparisons, five unavailable ablation records, calibration/EO records,
capacities, solver/slack evidence and descriptive simulated-expert statistics.
Source-path columns were removed from these submission copies only. Values and
missingness are unchanged; originals remain sealed. Blank cells denote unavailable
values, not zero. CSV fractions are not percentages unless explicitly stated.
Main policies labelled OvA in data are called OvA-Greedy in the main paper.

configuration.json omits data/output filesystem locations and the unexecuted
Pareto grid; environment.json omits host/platform metadata. Both contain only
allowlisted scientific settings. No repository, model, raw log, private source
snapshot, full study manifest, applicant-level dataset or user identifier is
included. This package does not itself supply a standalone training pipeline.

The PDF can be rebuilt with a standard LaTeX installation:
  latexmk -pdf supplement.tex
or with Tectonic and its normal package resources:
  tectonic supplement.tex
No experiment runs during this build. Tables are already generated from the
retained CSVs; all numeric values can be inspected directly in those files.

Included phases: main, ablations (including failures), group sensitivity,
capacity sensitivity, scalability, EO reliability, available calibration and
solver/slack audits. The full Pareto sweep was omitted before evaluation and
is not represented by partial results or a replacement sweep.

AI assistance and known/missing version/prompt information are disclosed in
Section 11 and ai_prompt_excerpts.txt. No AI-generated raster image is included.

CONTENTS_SHA256.json enumerates the explicit file allowlist with checksums.
This is a packaging checksum list, not the private scientific provenance manifest.
''')
    allow.append('README.md')
    # Isolated compilation: aux/log files never enter the submission allowlist.
    with tempfile.TemporaryDirectory(prefix='fairdefer-anon-supp-') as folder:
        stage=Path(folder)
        for name in allow:
            target=stage/name; target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(OUT/name,target)
        command=[args.tectonic,'-c','minimal','--untrusted','--keep-logs','--keep-intermediates']
        if not args.allow_downloads: command.append('--only-cached')
        result=subprocess.run(command+[str(stage/'supplement.tex')],capture_output=True,text=True)
        (HERE/'supplement_build_output.txt').write_text(result.stdout+result.stderr)
        for suffix in ['log','aux']:
            path=stage/f'supplement.{suffix}'
            if path.exists(): shutil.copy2(path,HERE/f'supplement_build.{suffix}')
        if result.returncode: raise RuntimeError((result.stdout+result.stderr)[-4000:])
        shutil.copy2(stage/'supplement.pdf',OUT/'supplement.pdf')
    allow.append('supplement.pdf')
    # Public inventory contains only anonymous relative names and checksums.
    (OUT/'CONTENTS_SHA256.json').write_text(json.dumps({n:sha(OUT/n) for n in sorted(allow)},indent=2)+'\n')
    allow.append('CONTENTS_SHA256.json')
    archive=HERE/'FairDefer_anonymous_supplement.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name in sorted(allow):
            info=zipfile.ZipInfo(name,date_time=(2026,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED; info.external_attr=0o100644<<16
            z.writestr(info,(OUT/name).read_bytes())
    assert archive.stat().st_size<25_000_000
    # Private traceability receipt is deliberately outside the archive.
    record=dict(created_utc=datetime.now(timezone.utc).isoformat(),source_manifest_sha256=SEAL,
        source_inputs=mapping,sanitized_copies=copies,explicit_allowlist=sorted(allow),
        zip_sha256=sha(archive),zip_bytes=archive.stat().st_size,
        pdf_sha256=sha(OUT/'supplement.pdf'),main_sha256=sha(ROOT/'AAMAS-manuscript.tex'))
    (HERE/'supplement_build_receipt.json').write_text(json.dumps(record,indent=2)+'\n')
    assert sha(manifest_path)==SEAL
    print(json.dumps({k:v for k,v in record.items() if k not in ['source_inputs','sanitized_copies','explicit_allowlist']},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tectonic',required=True)
    parser.add_argument('--allow-downloads',action='store_true')
    build(parser.parse_args())
