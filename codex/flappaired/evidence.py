from official import *
from scipy.special import logsumexp
import itertools
rng=np.random.default_rng(38156)
def statistic(ll):
 # common start vs unique independent uniform starts, summing latitudes exactly
 return logsumexp(ll,axis=0)-np.log(len(c.ARC_LATS))
def calibrated(k):
 tables={}
 for name in ['mix','high_flaperon','low','moderate']:
  pp=k.probs_by_class[name].reshape(31,1540)
  q=.92*pp/pp.sum(1)[:,None]+.08/1540
  assert np.allclose(q.sum(1),1)
  ll=np.log(q/q.mean(0))
  assert np.max(abs(statistic(ll)))<1e-12
  tables[name]=q,ll
 return tables
def draw(obs,tables):
 n=31*512
 ll=np.zeros((31,n));null=ll.copy()
 for _,_,cls in obs:
  q,rat=tables[cls]
  ll+=rat[:,np.concatenate([rng.choice(q.shape[1],512,p=p)for p in q])]
  null+=rat[:,rng.choice(q.shape[1],n,p=q.mean(0))]
 return statistic(ll),statistic(null)
def real(obs,tables):
 times=np.array([t for _,t,_ in obs])
 if len(obs)==3:ids=np.array(list(itertools.permutations(times)))
 else:ids=np.vstack([times,rng.permuted(np.tile(times,(8191,1)),axis=1)])
 ll=sum(tables[cls][1][:,220*r+ids[:,j]]for j,(r,t,cls)in enumerate(obs))
 return statistic(ll)
out=[]
for model,wind,k in allk():
 if wind not in ['baseline','dry','may','strict_nc','w_all']:continue
 tab=calibrated(k)
 for name in ['three_mix','ten_mix','early_mix','original']:
  obs=catalog[name];s=real(obs,tab)
  inj,control=draw(obs,tab)
  # Exact first and second moments factor by item under independent starts.
  cov=np.ones((31,31));expect=np.ones(31)
  for _,_,cls in obs:
   q,rat=tab[cls];cov*=np.exp(rat)@q.T;expect*=np.exp(rat)@q.mean(0)
  assert abs(expect-1).max()<1e-10
  se=np.sqrt((cov.mean()-1)/len(control))
  print(model,wind,name,round(np.exp(control).mean(),4),round(se,4),flush=True)
  assert abs(np.exp(control).mean()-1)<6*se
  assert np.median(inj)>np.median(control)
  q=np.quantile(control,.95)
  out.append([model,wind,name,len(obs),np.exp(s[0]),len(s),np.mean(s>=s[0]),len(inj),np.mean(control>=s[0]),np.exp(q),np.mean(inj>=q),np.exp(np.median(inj)),np.exp(np.median(control)),np.exp(control).mean(),se])
save('evidence','model wind panel n ratio permutations time_ge simulations independent_ge threshold95 power median_common median_ind sample_expectation exact_se',out)
