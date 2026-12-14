from forecast import *
def auc(y,p):
 n=y.sum()
 if n==0 or n==len(y):return np.nan
 return (np.sum(rankdata(p)*y)-n*(n+1)/2)/(n*(len(y)-n))
def resample(y,p,W): # W is B x N integer resampling counts
 index=np.argsort(p);yt=y[index];q=p[index]
 bound=np.flatnonzero(np.r_[True,np.diff(q)!=0]);b=W[:,index]
 p1=np.add.reduceat(b*yt,bound,axis=1);p0=np.add.reduceat(b*(1-yt),bound,axis=1)
 den=p1.sum(1)*p0.sum(1)
 a=np.sum(p1*(np.cumsum(p0,axis=1)-p0*.5),axis=1)/np.where(den>0,den,np.nan)
 mse=(W@((p-y)**2))/W.sum(axis=1)
 return a,mse
def controls():
 rng=np.random.default_rng(185744);n=64
 y=np.arange(n)%2
 assert auc(y,y)==1 and auc(y,-y)==0 and auc(y,0*y)==.5
 assert np.allclose(ridge(np.ones((64,3)),y,np.ones((12,3))),.5)
 s=[]
 for i in range(3000):
  score=rng.integers(0,8,n)
  q=rng.permutation(y)
  z=(score>3).astype(int)
  assert auc(z,score)==1 and auc(z,-score)==0
  v=auc(q,score);s.append(v)
  d=score[q==1,None]-score[q==0]
  assert v==np.mean((d>0)+.5*(d==0))
 assert abs(np.mean(s)-.5)<.005
 W=rng.multinomial(n,np.ones(n)/n,size=200)
 a,b=resample(y,score,W)
 for j in range(200):
  yb=np.repeat(y,W[j]);pb=np.repeat(score,W[j]);assert auc(yb,pb)==a[j] and b[j]==((yb-pb)**2).mean()
 pred=ridge(y[:,None],y,y[:,None]);assert auc(y,pred)==1 and min(pred[y==1])>.8
 print('shuffled labels',len(s),np.mean(s),np.quantile(s,[.025,.975]),'direct tied-pair checks passed')
def avg(rows,key):return np.array([v[key]for v in rows])
def scores(rows,place,era,task,block=0):
 yc=avg(rows,'y');result=[];C=int((yc<0).sum())
 for rule in ['known','low','high']:
  if rule!='known'and(block or place not in ('both','Reunion100')):continue
  v=[r for r in rows if r['y']>=0 or rule!='known']
  y=np.array([int(rule=='high')if r['y']<0 else r['y']for r in v])
  if not len(y):continue
  for model in models:
   p=avg(v,model);prob=model!='rankkm'
   result.append(dict(mode=era,site=place,task=task,block=block,method=rule,model=model,N=len(y),id_count=len({r['id']for r in v}),ground=y.sum(),censors=C,forecast=p.sum()if prob else '',mean=p.mean()if prob else '',obs=y.mean(),auc=auc(y,p),brier=np.mean((p-y)**2)if prob else ''))
 return result
def boot(rows,task):
 rng=np.random.default_rng(2718)
 v=[r for r in rows if r['y']>=0];y=avg(v,'y')
 stats=[]
 for key in ['id','year']:
  _,idx=np.unique(avg(v,key),return_inverse=True);n=1+max(idx)
  by={m:[]for m in models}
  for batch in range(20):
   W=rng.multinomial(n,np.ones(n)/n,size=100)[:,idx]
   for m in models:by[m].append(resample(y,avg(v,m),W))
  vals={k:np.concatenate(a,axis=1)for k,a in by.items()}
  for k,z in vals.items():
   for comp in ['none','base','shore','zone25','zone100']:
    if k==comp:continue
    c=z if comp=='none'else z-vals[comp]
    for metric,m in enumerate(['auc','brier']):
     if m=='brier'and k=='rankkm':continue
     lo,cen,hi=np.nanquantile(c[metric],[.025,.5,.975])
     stats.append(dict(task=task,cluster=key,model=k,subtract=comp,metric=m,lo=lo,median=cen,hi=hi,n_eff=np.isfinite(c[metric]).sum()))
 return stats
def hazards(rows,place,mode):
 out=[]
 for m in ['zone25','zone100']:
  for inside in [True,False]:
   sel=[v for v in rows if (v[m]>0)==inside];y=avg(sel,'y');n=len(y)
   if not n:continue
   a=(y==1).sum();u=(y<0).sum()
   out.append(dict(mode=mode,site=place,model=m,inside=inside,N=n,ids=len({r['id']for r in sel}),ground=a,censored=u,knownrate=a/(n-u),all0=a/n,all1=(a+u)/n,forecast_all=avg(sel,m).sum()))
 return out
def run():
 controls()
 with open('pred.csv')as file:
  rows=[{k:(v if k in ('id','site','mode','task')else int(v)if k in ('y','year','block')else float(v))for k,v in r.items()}for r in csv.DictReader(file)]
 S=[];Q=[];H=[]
 for mode,place in [('forward',s)for s in ['both',*primary,transfer]]+[('retro',transfer)]:
  for t in ['L0','L1','L2','day']:
   z=[r for r in rows if r['mode']==mode and r['task']==t and r['site']in(primary if place=='both'else[place])]
   S.extend(scores(z,place,mode,t))
   for b in sorted({r['block']for r in z}):S.extend(scores([r for r in z if r['block']==b],place,mode,t,b))
   if t=='day':H.extend(hazards(z,place,mode))
   if place=='both':Q.extend(boot(z,t))
 save('scores',S);save('uncertainty',Q);save('hazards',H)
if __name__=='__main__':run()
