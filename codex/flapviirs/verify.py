from rank import *
import math
def reference(n,b,u,r):
 lines=(raw/(n+'.ascii')).read_text().splitlines()
 assert lines[0]=='Dataset: '+u.split('/')[-1] and len(lines)==50
 assert np.max(abs(np.fromstring(lines[1].split(',',1)[1],sep=',')-lon))<.000051
 z=[];y=[];valid=[]
 for i,line in enumerate(lines[2:]):
  a,x=line.split(',',1);y.append(float(a.split('=')[1].split(']')[0]));z.append(np.fromstring(x,dtype=int,sep=','))
 z=np.array(z)
 assert z.shape==(48,120) and np.max(abs(y-lat))<.000051
 m=(raw/(n+'.das')).read_text().split('    lat {')[0]
 attrs={v.split()[1]:float(v.split()[2][:-1]) for v in m.splitlines() if len(v.split())==3 and v.split()[0] in ('Int16','Float32')}
 sc=round(attrs['scale_factor'],5);off=attrs['add_offset']
 q=np.where((z>=attrs['valid_min'])&(z<=attrs['valid_max'])&(z!=attrs['_FillValue']),z*sc+off,np.nan)
 v,_=field(n,b,u)
 assert np.allclose(v,q,equal_nan=True,atol=2e-12,rtol=0)
 good=np.isfinite(q)
 if not good.any():assert np.isnan(r['mean']);return np.nan,np.nan
 w=np.cos(np.deg2rad(lat));w2=w/(1-.00669437999*np.sin(np.deg2rad(lat))**2)**2
 col=np.nansum(q,axis=1);nw=good.sum(1)
 def estimate(w):return float(np.dot(w,col)/np.dot(nw,w))
 assert abs(estimate(w)-r['mean'])<1e-10
 return estimate(w),estimate(w2)
def ctrl():
 a=np.array([-32767,-32001,-32000,-27000,-26999,49,50,30000,30001])
 assert np.allclose(convert(a,'poc'),[np.nan,np.nan,0,1000,np.nan,np.nan,np.nan,np.nan,np.nan],equal_nan=True)
 assert np.allclose(convert(a,'Kd_490'),[np.nan]*6+[.01,6,np.nan],equal_nan=True)
 yr=np.arange(15);yr[0]=yr[2];assert rank(yr)==13.5
 rng=np.random.default_rng(109797)
 null=[];err=[];hits=0
 for i in range(4096):
  z=rng.normal(size=15)
  null.append(rank(z));z[2]=z.max()+.05;hits+=rank(z)==1
  a=rng.normal(size=W.shape)
  b=np.where(rng.random(size=a.shape)>.5,a+.028,np.nan)
  a=np.where(rng.random(size=a.shape)>.8,np.nan,a)
  _,delta=paired(a,b)
  err.append(abs(delta+.028))
 print('synthetic max hits, pair injection error, shuffled rank mean and rank-one count',hits,max(err),np.mean(null),null.count(1))
 assert hits==4096 and abs(np.mean(null)-8)<.25 and max(err)<1e-12
if __name__=='__main__':
 ctrl()
 data,rec=read()
 d=[];tests=0
 for n,b,u in items():
  if n not in data:continue
  m,e=reference(n,b,u,rec[n])
  tests+=48*120
  if np.isfinite(m):d.append(abs(e-m))
 print('matched cells',tests,'max ellipsoid change',max(d))
 for q in csv.DictReader(open('ranks.csv')):
  if q['period'] in ['five','post','pre']:continue
  k=q['period'];b=q['band'];a=[]
  for y in years:
   loc=f'8D_{y}{int(k):03}_{b}'
   if loc in rec and rec[loc]['period']=='8-day' and rec[loc]['version'].startswith('R2022.') and np.isfinite(rec[loc]['mean']):a.append((rec[loc]['mean'],y))
  t=sum(v>dict((y,v) for v,y in a)[2014] for v,y in a)+1
  assert t==float(q['rank'])
 print('30 individual mean ranks independently reproduced')
