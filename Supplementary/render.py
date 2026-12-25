from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.utils import simpleSplit
import pandas as p
c=Canvas('FairDefer_numerical_supplement.pdf',pagesize=(612,792))
c.setTitle('FairDefer | Supplementary numerical evidence')
c.setAuthor('Mahender Kumar and Carsten Maple')
ink='#142B45'; teal='#006960'
def txt(x,y,s,z=10,b=False,col=ink):
 c.setFillColor(col);c.setFont('Helvetica-Bold' if b else 'Helvetica',z);c.drawString(x,y,str(s))
def start(n,title):
 txt(36,752,'FAIRDEFER    /    SUPPLEMENTARY EVIDENCE',10,1,teal);txt(36,714,title,20,1)
 txt(36,24,'Mahender Kumar  /  Carsten Maple                                      Findings of AAMAS 2027',9);txt(554,24,n,10,1)
def para(y,s):
 for l in simpleSplit(s,'Helvetica',10,536):
  txt(36,y,l);y-=14
 return y-10
def table(y,rows,widths,h=17):
 for j,row in enumerate(rows):
  c.setFillColor(ink if j==0 else ('#E9F3F3' if j%2 else '#F6F8FB'));c.rect(36,y-5,540,h,fill=1,stroke=0)
  x=41
  for v,w in zip(row,widths):
   assert c.stringWidth(str(v),'Helvetica-Bold' if j==0 else 'Helvetica',8.5)<w-3,(v,w)
   txt(x,y,v,8.5,j==0,'#ffffff' if j==0 else ink);x+=w
  y-=h
 return y-13
def read(n):return p.read_csv(n+'.csv')
start(1,'S1   Absolute outcomes and human review')
y=para(686,'Each row averages 25 trials on the same held-out month. Cost is per 100 alerts. EO, deferral and cost gaps are absolute differences between age groups. Concentration is the largest within-group share of human reviews assigned to a single expert. The final three columns give deferral rates as proportions.')
m=read('S1_absolute')
names={'Only Def':'F1 only','DeCCaF':'DeCCaF','FairDefer-0.02':'FD .02','FairDefer-0.05':'FD .05'}
rows=[['Alert','Lambda','Policy','Cost','EO gap','Def. gap','Cost gap','Conc.','Overall','Age <50','Age 50+']]
for ar,l,method,*r in m.values:rows.append([f'{ar:.0%}',l,names[method]]+[f'{v:.5f}' if j==3 else f'{v:.4f}' for j,v in enumerate(r)])
y=table(y-10,rows,[36,46,58,49,46,50,54,46,49,52,54],18)
y=para(y,'FD .02 and FD .05 enable F0, F1 and F2. F1 only is the Only Def ablation. Each group gap is computed within trial before averaging. Subtracting the two displayed mean rates can therefore give a smaller value than the mean absolute gap.')
y=para(y,'We recovered group referral counts from the total referrals, age counts and absolute deferral gap. Each trial had one admissible integer solution. Saved group rates confirm all 450 main-policy estimates. F1-only estimates use the matched main-run group sizes. See README.md for the calculation.')
assert y>30;c.showPage()
start(2,'S2   What changes beyond deferral parity?')
y=para(685,'The contrast is FairDefer-.02 minus F1 only. Negative differences favour FairDefer for realised EO disparity. Intervals use paired trial differences and 24 degrees of freedom, without adjustment for multiple comparisons. These post-hoc comparisons describe variability conditional on the fixed test cases.')
s=read('S2_paired');s=s[(s.policy=='FairDefer-0.02')&(s.reference=='Only Def')&(s.metric=='delta_eo')]
rows=[['Alert','Lambda','Pairs','Mean difference','Lower 95%','Upper 95%','Excludes zero']]
for ar,l,_,_,_,n,v,lo,hi in s.values:rows.append([f'{ar:.0%}',l,n,f'{v:+.6f}',f'{lo:+.6f}',f'{hi:+.6f}','Yes' if hi<0 or lo>0 else 'No'])
y=table(y-8,rows,[49,64,53,110,85,85,94],19)
y=para(y,'At 15% alerts and lambda 0.285, mean EO disparity fell from 0.06347 to 0.03464, a 45.4% reduction. Four intervals exclude zero. The other two leave the direction uncertain.')
txt(36,y-5,'S4   Capacity check and missing observations',13,1,teal)
y=para(y-27,'Individual expert capacities implied F2 in 1,309 of 1,310 paired batches. The exception was trial 14, batch 4 at 5% alerts and lambda 0.285. Excluding that trial or retaining only pairs with all batches solved to optimality preserved the four-regime result. The latter check retained 20 to 25 pairs per regime. This comparison cannot fully isolate F0 from F2.')
y=para(y,'Five of 750 ablation evaluations were incomplete. No missing outcome was imputed. All 150 F1-only evaluations were complete and matched by alert rate, cost ratio, trial ID and seed.')
rows=[['Trial ID','Alert','Lambda','Policy','Seed']]+[[i,f'{ar:.0%}',l,a,b] for ar,l,i,b,a,_ in read('S2_missing').values]
y=table(y-5,rows,[80,70,90,140,160],18)
txt(36,y,'S5   Calibration among alerts',13,1,teal)
y=para(y-22,'Across 12 age-by-regime cells, the mean trial ratio of observed positives to expected positive mass ranged from 1.219 to 1.365. Observed counts therefore exceeded expected mass by approximately 22-37% using expected mass as the denominator.')
assert y>30;c.showPage()
start(3,'S3   Sampling variation in equal opportunity')
y=para(685,'Each cell counts the FairDefer strata inside a 95% bootstrap reference band, out of six regimes times two tolerances. We recomputed inclusion from the archived observed values and quantiles. Each trial-level correlation uses 25 within-trial batch means. These comparisons are descriptive.')
g=read('S3_counts')
rows=[['Level','Statistic','Sampled labels','Fixed, independent','Fixed, paired']]
for (lev,metric),r in g.groupby(['level','metric']):
 d=r.set_index('variant').inside
 rows.append(['Batch' if lev=='batch' else 'Trial mean',{'pearson_abs_eo':'Pearson, absolute gap','spearman_abs_eo':'Spearman, absolute gap','sd_realised_abs_eo':'SD, realised absolute gap','pearson_signed_tpr_diff':'Pearson, signed difference'}[metric]]+[str(d[v])+'/12' for v in ['full','decision_independent','decision_paired']])
y=table(y-10,rows,[75,149,100,120,96],20)
y=para(y,'The full model placed 11 of 12 batch Pearson correlations inside the bands, but only seven of 12 observed across-batch standard deviations. Both fixed-label variants covered all 12 standard deviations. Agreement on correlation alone cannot establish model calibration.')
txt(36,y,'Simulation and eligibility',13,1,teal)
y=para(y-21,'The archived analysis used 500 replicates per batch and variant with base seed 20261122. Routing, group membership and expected EO were held fixed. In the full model, the label was drawn from a Bernoulli distribution with the fitted case risk. Decisions were sampled using the assigned worker’s conditional false-negative and false-positive probabilities.')
y=para(y,'Fixed-label variants kept the observed labels. Decision draws were independent across policies or paired using common random numbers for the same case, worker and replicate. The reference bands use the 2.5th and 97.5th percentiles. Cases recur across trials, and the simulations do not account for retraining or reassignment.')
y=para(y,'At least two groups with expected positive mass of five or more were required. Of 10,480 batch-policy records, 10,216 qualified, including 2,554 FairDefer records. Simulated absolute gaps with zero positives in an eligible group were undefined. The source audit records 79 such batch-replicates under sampled labels and none under fixed labels. Undefined observations were omitted from the corresponding correlation calculation.')
txt(36,y,'S6   Across-batch variation',13,1,teal)
y=para(y-22,'The observed across-batch SD of expected EO ranged from 0.00139 to 0.01583. S3_bootstrap.csv supplies each observed statistic and band. S6_batch.csv reports eligible counts and SDs for the 12 FairDefer strata. This supplement reanalyses saved outputs without rerunning the simulations.')
assert y>30;c.showPage();c.save()
