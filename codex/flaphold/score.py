from flow import *
from collections import Counter
def points(r):return np.array([float(r['x']),float(r['y'])])
def end(r):return np.array([float(r['lon']),float(r['lat'])])
def bearing(x,y):return G.inv(*x,*y)[0]
def distance(x,y):return G.inv(*x,*y)[2]/1000
def win(a,b):
 return .5 if abs(a-b)<1e-7 else float(a<b)
def build():
 z=read('starts.csv');extra={q['ID']for q in read('extra.csv')}
 w=Counter(q['wmo']for q in z if q['first']=='1' and q['group']=='new')
 out=[];paths={}
 for r in read('paths.csv'):
  key=(r['id'],r['day'],int(r['days']),float(r['h']),r['axis'],int(r['sign']),int(r['model']))
  assert key not in paths;paths[key]=r
 endpoints={(q['id'],q['day'],int(q['duration'])):q for q in read('endpoints.csv')}
 for q in z:
  if q['group']=='prior'and q['first']=='0':continue
  ID=q['id'];day=q['day'];s=points(q)
  for d in [30,90]:
   obs=endpoints[ID,day,d]
   known=int(obs['valid'])
   y=points(obs)if known else None
   for h in [.25,.125]:
    for m in (list(range(5))if h==.25 else [0,1,2])+[5]:
     def record(axis,sign):
      r=paths[ID,day,d,h,axis,sign,min(m,4 if h==.25 else 2)]
      return (end(r),int(r['stop']))if m!=5 else (points(r),0)
     true,fail=record('actual',0)
     row=dict(id=ID,day=day,first=int(q['first']),hashed=int(q['hashed']),group=q['group'],local=int(q['local']),strict=int(ID not in extra and w[q['wmo']]==1),days=d,h=h,model=m,known=known,stop=fail)
     row['error']=distance(true,y)if known and not fail else np.nan
     row['angle']=abs((bearing(s,y)-bearing(s,true)+180)%360-180)if m!=5 and known and not fail and distance(s,true)>0 else np.nan
     for axis in labels:
      for sign,k in [(-1,'m'),(1,'p')]:
       decoy,stop=record(axis,sign)
       row[axis+k]=win(row['error'],distance(y,decoy))if known and not fail and not stop else np.nan
      row[axis]=.5*(row[axis+'m']+row[axis+'p'])
     out.append(row)
 save('cases.csv',out);return out
def summarize(cases):
 rng=np.random.default_rng(185)
 rows=[];compar=[];rates=[]
 profiles=['new','hashed','strict','prior','attached','local']+[str(i) for i in DAYS]+['omit'+str(i)for i in DAYS]
 for profile in profiles:
  test=lambda z: (z['group']==(profile if profile in ['prior','attached']else 'new') and (z['hashed'] if profile=='hashed'else z['first']) and (z['local'] if profile=='local'else True) and (z['strict']if profile=='strict'else True) and (z['day']==profile if profile.startswith('201')else z['day']!=profile[4:]if profile.startswith('omit')else True))
  for h in ([.25,.125]if profile=='new' else [.25]):
   for d in [30,90]:
    def sub(m):return [q for q in cases if test(q) and q['h']==h and q['days']==d and q['model']==m]
    models=[0,1,2,3,4,5]if h==.25 else [0,1,2,5]
    z={m:sub(m)for m in models}
    ids=[q['id']for q in z[0]];N=len(ids)
    if not N:continue
    assert len(set(ids))==N and all([q['id']for q in g]==ids for g in z.values())
    base=dict(profile=profile,h=h,d=d,n=N,observed=sum(r['known']for r in z[0]))
    def vals(key):return np.array([[r[key]for r in z[m]]for m in models])
    active=np.isfinite(vals('error')[:3]).all(0)
    for i,m in enumerate(models):
     E=vals('error')[i];ok=active&np.isfinite(E);v=E[ok]
     a=vals('angle')[i,ok]
     rows.append(dict(**base,model=m,stop=int(sum(vals('stop')[i]>0)),valid=len(v),median=np.median(v)if len(v)else '',near=int(sum(v<120)),angle=np.median(a)if m!=5 and len(v)else '',forward=int(sum(a<90))if m!=5 else ''))
    for key in ['error','angle']+labels:
     values=vals(key);used=np.isfinite(values[:3]).all(0)
     def avg(y):return np.median(y,axis=-1)if key in ['angle','error']else np.mean(y,axis=-1)
     n=sum(used)
     if key in labels:
      for i,m in enumerate(models):
       ok=used&np.isfinite(values[i]);v=values[i,ok]
       rates.append(dict(**base,axis=key,model=m,valid=len(v),right=sum(v),mean=avg(v)if len(v)else '',lower=sum(v)/N,upper=(sum(v)+N-len(v))/N,plus=np.mean(vals(key+'p')[i,ok])if len(v)else '',minus=np.mean(vals(key+'m')[i,ok])if len(v)else ''))
     if n==0:continue
     for ref in [0,1]:
      gain=(values[2,used]-values[ref,used])*(1 if key in labels else -1)
      sign=int(sum(gain>0));same=int(sum(gain==0))
      if n>=2:
       idx=rng.integers(0,n,(8192,n))
       low,high=np.quantile(avg(gain[idx]),[.025,.975])
      else:low=high=''
      compar.append(dict(**base,score=key,ref=ref,valid=n,wins=sign,tie=same,gain=avg(gain),low=low,high=high,worstwins=sign/N,bestwins=(sign+N-n)/N))
 save('summary.csv',rows);save('gain.csv',compar);save('rank.csv',rates)
if __name__=='__main__':
 labels=[r['label']for r in read('axes.csv')]
 summarize(build())
