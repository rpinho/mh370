from analyze import *
years=np.arange(2003,2025)
dates=np.arange(65,98,8)
target=list(years).index(2014)
def rank(x,low=False):
 x=np.array(x)
 if low:x=-x
 return np.array([1+np.count_nonzero(x>v)+.5*(np.count_nonzero(x==v)-1) if np.isfinite(v) else np.nan for v in x])
def strat(z):
 q=z.reshape(4,12,4,30);w=W.reshape(4,12,4,30)
 if (np.isfinite(q).sum((1,3))<36).any():return np.nan
 m=np.nansum(q*w,(1,3))/(np.isfinite(q)*w).sum((1,3))
 return np.average(m,weights=w.sum((1,3)))
def paired(z,other):
 ok=np.isfinite(z)&np.isfinite(other)
 return W[ok].sum()/W.sum(),avg(np.where(ok,z,np.nan)),avg(np.where(ok,other,np.nan))
def record(name,m,z):
 n=int(np.isfinite(m).sum())
 return {name:m[z],name+'_rank':rank(m)[z],name+'_n':n}
def examine(data,b):
 vals=np.array([[data[f'{y}{day:03}_{b}'] for day in dates] for y in years])
 vals[years==2022,3:]=np.nan
 fields={key:np.array([[op(q) if np.isfinite(q).any() else np.nan for q in s] for s in vals]) for key,op in [('raw',avg),('strat',strat),('median',np.nanmedian),('uniform',np.nanmean)]}
 u=fields['raw'];r=np.stack([rank(z) for z in u.T],axis=1);V=np.isfinite(vals)
 cov=(V*W).sum((2,3))/W.sum()
 target_z=vals[target]
 compar=np.array([[paired(q,v) for q,v in zip(target_z,row)] for row in vals])
 year_rows=[];matched=[];summaries=[]
 for j in range(6):
  d=dates[j] if j<5 else 'five'
  idx=[j] if j<5 else list(range(5))
  x={k:a[:,idx].mean(1) for k,a in fields.items()}
  # Centering by date does not change ranks among complete series.
  centered=(u[:,idx]-np.nanmedian(u[:,idx],axis=0)).mean(1)
  assert np.array_equal(rank(centered),rank(x['raw']),equal_nan=True)
  rows=[]
  for i,y in enumerate(years):
   z={'band':b,'window':d,'year':y,'coverage':cov[i,idx].mean(),'min_cover':cov[i,idx].min(),'mean_rank':r[i,idx].mean(),'worst':r[i,idx].max(),'centered':centered[i]}
   for k,v in x.items():z.update(record(k,v,i))
   rows.append(z);year_rows.append(z)
   if i!=target:
    cov0,A,B=compar[i,idx,:].T
    matched.append(dict(band=b,window=d,compared=y,min_common=cov0.min(),mean_common=cov0.mean(),mean_2014=A.mean(),mean_other=B.mean(),delta_2014=A.mean()-B.mean()))
  q=rows[target].copy()
  q['mean_rank_place']=rank([y['mean_rank'] for y in rows],low=True)[target]
  q['worst_place']=rank([y['worst'] for y in rows],low=True)[target]
  other=np.delete(x['raw'],target)
  q.update(other_median=np.nanmedian(other),pct_over_other_median=(q['raw']/np.nanmedian(other)-1)*100,higher=' '.join(map(str,years[x['raw']>q['raw']])))
  for threshold in [0,.25]:
   k='pair' if threshold==0 else 'overlap25'
   select=[z for z in matched if z['window']==d and z['min_common']>=threshold and np.isfinite(z['delta_2014'])]
   q[k+'_n']=len(select)
   q[k+'_wins']=sum(z['delta_2014']>0 for z in select)
   q[k+'_losses']=' '.join(str(z['compared']) for z in select if z['delta_2014']<0)
  summaries.append(q)
 omissions=[]
 for i in range(5):
  s=np.delete(u,i,axis=1).mean(1)
  c=np.delete(compar,i,axis=1)
  diff=(c[:,:,1]-c[:,:,2]).mean(1)
  omissions.append(dict(band=b,omitted=dates[i],estimate=s[target],rank=rank(s)[target],n=np.isfinite(s).sum(),pair_wins=sum(diff>0),n_pair=np.isfinite(diff).sum()-1))
 return year_rows,matched,summaries,omissions
if __name__=='__main__':
 data=analyze()
 for name,(x,y) in zip(['annual','pairs','summary','omit'],zip(examine(data,'Kd_490'),examine(data,'adg_443'))):output(name,x+y)
