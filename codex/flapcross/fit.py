import numpy as np,csv,datetime as dt
from pyproj import Geod
v=np.load('ship.npz')
t=v['time'];x,y=v['LONGITUDE'].astype(float),v['LATITUDE'].astype(float)
assert np.all(v['TIME_QC']==1) and np.all(v['POSITION_QC']==1)
n=1731468-1711961
az,_,d=Geod(ellps='WGS84').inv(x[:-2],y[:-2],x[2:],y[2:])
s=np.r_[np.nan,d/((t[2:]-t[:-2])*86400)*np.exp(1j*np.deg2rad(az)),np.nan]
u=v['NSCT'].astype(float)+1j*v['EWCT'].astype(float)
z=v['DEPH']
ok=(v['DEPH_QC']==1)&(v['EWCT_QC']==1)&(v['NSCT_QC']==1)&(abs(u)<5)
start=dt.datetime(1950,1,1)
def date(j):return (start+dt.timedelta(days=t[j])).isoformat(timespec='seconds')
def day(a):return (dt.datetime.fromisoformat(a)-start).days
def events(w,g):
 k=np.arange(1+w+g,n-w-g)
 def stat(a):return a[k[:,None]+np.arange(-g-w,-g)],a[k[:,None]+np.arange(g,g+w)]
 sl,sr=stat(s)
 ds=sr.mean(1)-sl.mean(1)
 good=(abs(ds)>=2)&(sl.std(1)<.55)&(sr.std(1)<.55)&(np.maximum(abs(sl).max(1),abs(sr).max(1))<8)&((t[k+g+w]-t[k-g-w])*86400<2*(g+w)*135)
 ix=np.where(good)[0]
 out=[]
 for j in ix[np.argsort(-abs(ds[ix]))]:
  if any(abs(k[j]-p)<2*(w+g)+1 for p in out):continue
  out.append(k[j])
 return sorted(out)
def paired(w,g,lo,hi):
 ev=events(w,g);out=[]
 for j in ev:
  L=np.arange(j-g-w,j-g);R=np.arange(j+g,j+g+w)
  vals=[]
  for depth in np.arange(lo,hi+1,24)+.34:
   def avg(q):
    a,b=np.where(ok[q]&(abs(z[q]-depth)<.01))
    if len(a)<.6*w:return None
    return u[q[a],b].mean(),s[q[a]].mean()
   l=avg(L);r=avg(R)
   if l is None or r is None:continue
   vals.append([r[0]-l[0],r[1]-l[1]])
  if len(vals)<max(1,((hi-lo)//24+1)*.4):continue
  do,ds=np.mean(vals,axis=0)
  out.append((j,t[j],ds,do,len(vals),s[L].mean(),s[R].mean()))
 return out
def fit(s,o):return np.sum(s.conj()*o,axis=-1)/np.sum(abs(s)**2,axis=-1)
def model(b):
 raw=list(csv.DictReader(open('../../flapshipref/src/paired.csv')))
 a=[i for i in raw if i['local']=='1' and i['common']=='1']
 ix=np.array([int(r['idx'])-1711961 for r in a])
 assert len(ix)==154 and min(ix)>=n and ok[ix,0].all()
 p=np.array([float(r['N'])+1j*float(r['E']) for r in a])
 assert max(abs(u[ix,0].imag-[float(r['obs_E']) for r in a]))<1e-6
 return (s[ix]+(u[ix,0]-s[ix])/(1-b)-p).mean()
def run():
 rng=np.random.default_rng(12032014)
 result=[];evs=[]
 for w,g in [(7,3),(5,2),(10,4),(7,6)]:
  for lo,hi in [(52,532),(52,52),(52,244),(268,532)]:
   out=paired(w,g,lo,hi)
   if not out:continue
   j,t0,ds,do,c,left,right=map(np.array,zip(*out))
   for a,b,e,f,depths,l,r in out:
    evs.append([w,g,lo,hi,a+1711961,date(a),depths,e.real,e.imag,f.real,f.imag,abs(l),abs(r)])
   for name,m in [('all',t0>0),('early',t0<day('2014-11-20')),('late',t0>=day('2014-11-20')),('station',np.minimum(abs(left),abs(right))<.6),('turn',np.minimum(abs(left),abs(right))>=.6)]:
    if sum(m)<3:continue
    days,h=np.unique(t0[m].astype(int),return_inverse=True)
    a=ds[m];b=do[m];k=fit(a,b)
    count=8192
    idx=rng.integers(0,len(days),size=(count,len(days)))
    den=np.bincount(h,weights=abs(a)**2)
    dot=a.conj()*b
    num=np.bincount(h,weights=dot.real)+1j*np.bincount(h,weights=dot.imag)
    boot=num[idx].sum(1)/den[idx].sum(1)
    null=(num*np.exp(1j*rng.uniform(-np.pi,np.pi,(count,len(days))))).sum(1)/sum(den)
    inj=.04+.03j
    assert np.max(abs(fit(a,a*inj+b)-k-inj))<1e-12
    assert np.max(abs((null+inj)-null-inj))<1e-12
    residual=model(k);q=np.quantile(boot.real,[.025,.975]);r=np.quantile(boot.imag,[.025,.975])
    result.append([w,g,lo,hi,name,len(a),len(days),k.real,k.imag,*q,*r,np.sum(abs(null)>=abs(k)),np.max(den)/den.sum(),residual.imag,residual.real])
    if w==7 and g==3:print(lo,hi,name,len(a),len(days),np.round([k.real,k.imag,*q,*r,residual.imag,residual.real],4))
 for p,fields,rows in [('events','width gap lo hi idx utc depths ds_N ds_E do_N do_E before after',evs),('sensitivity','width gap lo hi subset n days b_N b_E low_N high_N low_E high_E null_ge max_weight err_E err_N',result)]:
  with open(p+'.csv','w')as f:
   writer=csv.writer(f,lineterminator='\n');writer.writerow(fields.split());writer.writerows(rows)
if __name__=='__main__':run()
