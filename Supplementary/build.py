from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import t
read=lambda name:pd.read_csv('inputs/'+name+'.csv')
m,a,b,d,q,f,c=map(read,['main','ablation','batch','absolute_fairness_trials','conditional_vs_original_bootstrap','f2_redundancy_groups','positive_mass_audit'])
k=['alert_rate','lambda']; key=k+['trial','seed'];pol=['DeCCaF','Only Def','FairDefer-0.02','FairDefer-0.05']
save=lambda x,n:x.to_csv('S'+n+'.csv',index=False,float_format='%.12g')
x=pd.concat([m[m.method.isin(pol)],a[a.method=='Only Def']]).copy()
assert x.complete.all() and len(x)==600 and not x.duplicated(key+['method']).any()
assert x.groupby(key).nunique().n.eq(1).all()
n=b[b.method=='DeCCaF'].groupby(key+['group']).n.sum().unstack().reset_index().rename(columns={0:'young',1:'older'})
x=x.merge(n,on=key,validate='m:1')
assert (x.young+x.older==x.n).all()
def rates(r):
 total=round(r.n*r.deferral_rate)
 assert abs(total-r.n*r.deferral_rate)<1e-7
 vals=set()
 for sign in [1,-1]:
  u=round((total+sign*r.delta_def*r.older)*r.young/r.n)
  v=total-u
  if 0<=u<=r.young and 0<=v<=r.older and abs(abs(u/r.young-v/r.older)-r.delta_def)<1e-9:vals.add((u/r.young,v/r.older))
 return next(iter(vals)) if len(vals)==1 else (np.nan,np.nan)
x['under50'],x['age50plus']=zip(*x.apply(rates,axis=1))
z=x.merge(d,on=key+['method'],suffixes=('','_ref'))
assert len(z)==450
for h,v in [('under50','deferral_rate_g0'),('age50plus','deferral_rate_g1'),('delta_eo','stream_delta_eo'),('delta_def','delta_def_ref'),('delta_cost','delta_cost_ref')]:assert np.allclose(z[h],z[v])
print(x.under50.isna().sum())
metrics=['cost_per100','delta_eo','delta_def','delta_cost','delta_conc','deferral_rate','under50','age50plus']
assert x[metrics].notna().all().all()
means=x.groupby(k+['method'])[metrics].mean().reset_index()
save(means,'1_absolute')
save(x[key+['method','young','older']+metrics],'1_trials')
y=x.pivot(index=key,columns='method',values=metrics+['optimal_fraction'])
rows=[]
for (ar,l),w in y.groupby(level=k):
 for p in pol[2:]:
  for ref in pol[:2]:
   for metric in metrics:
    g=w[metric][p]-w[metric][ref]
    assert len(g)==g.count()==25
    h=t.ppf(.975,24)*g.sem()
    rows.append([ar,l,p,ref,metric,len(g),g.mean(),g.mean()-h,g.mean()+h])
s=pd.DataFrame(rows,columns=k+['policy','reference','metric','pairs','difference','lower','upper'])
save(s,'2_paired')
print(s[(s.metric=='delta_eo') & (s.reference=='Only Def') & (s.policy==pol[2])].to_string(index=False))
save(a[~a.complete][key+['method','scenario']],'2_missing')
q=q[q.method.isin(pol[2:]) & q.metric.isin(['pearson_abs_eo','spearman_abs_eo','pearson_signed_tpr_diff','sd_realised_abs_eo'])].copy()
q['outside']=(q.observed<q.boot_q025)|(q.observed>q.boot_q975)
assert (q.outside==q.outside_95_band).all() and len(q)==288
save(q,'3_bootstrap')
g=q.groupby(['level','metric','variant']).outside.agg(['size','sum']).reset_index().rename(columns={'size':'strata','sum':'outside'})
g['inside']=g.strata-g.outside
save(g,'3_counts')
ff=f[f.method==pol[2]].groupby(key+['batch']).capacity_below_cap_for_all_experts.all().reset_index()
print(ff.iloc[:,-1].value_counts(),ff[~ff.iloc[:,-1]])
save(ff,'4_capacity')
save(c[k+['group','mean_obs_pos','mean_exp_pos','trial_mean_ratio_obs_over_exp','rel_excess_pct']],'5_calibration')
bb=b[b.method.isin(pol[2:])].groupby(k+['method','trial','batch']).agg(groups=('eligible','sum'),pred=('expected_tpr',lambda r:r.max()-r.min()),obs=('realised_tpr',lambda r:r.max()-r.min())).reset_index()
bb=bb[bb.groups==2]
assert len(bb)==2554
u=bb.groupby(k+['method']).agg(n=('pred','size'),expected_sd=('pred','std'),realised_sd=('obs','std')).reset_index()
print(u.expected_sd.agg(['min','max']))
save(u,'6_batch')
sens=[]
for (ar,l),w in y.groupby(level=k):
 for name,mask in [('exclude_exception',w.index.get_level_values('trial')!=14 if ar==.05 and l==.285 else np.ones(len(w),bool)),('all_batches_optimal',(w.optimal_fraction[pol[2]]==1)&(w.optimal_fraction['Only Def']==1))]:
  v=w[mask].delta_eo
  g=v[pol[2]]-v['Only Def']
  h=t.ppf(.975,len(g)-1)*g.sem()
  sens.append([ar,l,name,len(g),g.mean(),g.mean()-h,g.mean()+h])
save(pd.DataFrame(sens,columns=k+['check','pairs','difference','lower','upper']),'2_sensitivity')
