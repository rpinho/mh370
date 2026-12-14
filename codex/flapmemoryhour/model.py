from io_gdp import *
def vector(a,b):
 az,_,m=geo.inv(*a.T,*b.T)
 return az,m
def project(p,az,m,h):return np.array(geo.fwd(*p.T,az,m*h/6)[:2]).T
def adjacent(t,f,v,step):
 n=len(v);a,b=12//step,24//step
 mask=np.zeros(n,dtype=bool)
 if n<a+b+1:return mask
 good=(np.diff(t)==step)&(np.diff(f)==0)
 runs=np.r_[0,np.cumsum(~good)]
 mask[a:n-b]=runs[a+b:]==runs[:n-a-b]
 return mask&v
def build():
 verify();h=read('zalt');s=read('z6')
 assert set(h)==set(s) and len(h)==14
 assert sum(q[2].sum()for q in h.values())==10681 and sum(q[2].sum()for q in s.values())==1806
 cols=['id','hour','flag','gps','reported_zero_all','six_ok','x','y']
 r=[];sl=[];hl=[]
 for i in sorted(h):
  t,p,v,flag,gps,gap=h[i];t6,p6,v6,f6,*_=s[i];ok6=adjacent(t6,f6,v6,6);j6={t6[j]:j for j in np.flatnonzero(ok6)}
  for j in np.flatnonzero(adjacent(t,flag,v,1)):
   t0=t[j];hh=p[j-12:j+25]
   assert len(hh)==37 and np.all(np.isfinite(hh))
   zero=np.all(gap[j-12:j+25:3]==0)
   if t0 in j6:
    a=j6[t0];ss=p6[a-2:a+5]
    assert np.all(f6[a-2:a+5]==flag[j]) and len(ss)==7
   else:ss=np.full((7,2),np.nan)
   r.append([i,t0,flag[j],gps,zero,t0 in j6,*p[j]])
   sl.append(ss);hl.append(hh)
 m=np.array(r)
 return {k:m[:,j].astype('i8'if j<6 else 'f8')for j,k in enumerate(cols)},np.array(hl),np.array(sl)
def geosep(sh,p):return np.array([s.km(p)for s in sh.values()])
def estimate(p,tt,sh,near):
 r={};j=12//tt;delta=6//tt;p0=p[:,j]
 a,b=p[:,j-2*delta],p[:,j-delta]
 recent=vector(b,p0);gap=vector(a,b)
 def coast(x):
  out=np.empty(len(x))
  for k,s in enumerate(sh.values()):
   ix=near==k
   if ix.any():out[ix]=s.km(x[ix])
  return out
 d0=coast(p0)
 for h in ([3,6,12,24]if tt==1 else [6,12,24]):
  endpoint=p[:,j+h//tt]
  v,d=vector(p0,endpoint)
  shoreline=coast(endpoint)
  ds=shoreline-d0
  r[f'still_{h}']=d/1000
  r[f'still_coast_{h}']=abs(ds)
  for k,(az,m) in zip(['recent','gap'],[recent,gap]):
   pred=project(p0,az,m,h)
   di=coast(pred)-d0
   r[f'{k}_{h}']=dist(pred,endpoint)
   r[f'{k}_cos_{h}']=np.cos(np.deg2rad(az-v))
   r[f'{k}_coast_{h}']=abs(di-ds)
   r[f'{k}_dir_{h}']=((ds*di)>0).astype(float)
   r[f'{k}_bias_{h}']=di-ds
   r[f'{k}_land_{h}']=(di+d0<0).astype(float)
 return r
def run():
 m,h,s=build();sh=shores();co=geosep(sh,h[:,12]);m['coast_km']=co.min(axis=0);m['island']=co.argmin(axis=0)
 assert m['id'].max()<2**53 and not np.any(m['coast_km']<0)
 ix=m['six_ok'].astype(bool)
 r=estimate(h,1,sh,m['island']);s6=estimate(s[ix],6,sh,m['island'][ix])
 for k,v in s6.items():
  r['six_'+k]=np.full(len(ix),np.nan)
  r['six_'+k][ix]=v
 for k in r:r[k]=np.round(r[k],8)
 with open('scores.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow([*m,'utc',*r])
  for j,t in enumerate(m['hour']):w.writerow([*(m[k][j]for k in m),label(t),*(r[k][j]for k in r)])
 print(len(ix),'origins',sum(ix),'six-hour paired')
 return {**m,**r}
if __name__=='__main__':run()
