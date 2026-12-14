import numpy as np,sys,os,hashlib
from pathlib import Path
from pyproj import Geod,Transformer
from scipy.integrate import solve_ivp
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'earlierarc'))
import earlier as e
g=Geod(ellps='WGS84');sea=(94.1292,5.3686);high=(94.2124,5.3539)
az,_,size=g.inv(*sea,*high)
p=g.fwd(*sea,az,size*10700/(38000*.3048))[:2]
t0=-263.;assert t0==(18-19)*3600+55*60+37
def dist(x,y,target):
 return g.inv(x,y,np.full_like(x,target[0]),np.full_like(y,target[1]))[2]
def controls():
 rng=np.random.default_rng(771);n=4096
 tr=Transformer.from_crs(4326,f'+proj=aeqd +lat_0={p[1]} +lon_0={p[0]} +datum=WGS84 +units=m',always_xy=True)
 ang=rng.uniform(-180,180,n);d=rng.uniform(100.,1.e5,n)
 x,y,_=g.fwd(np.full(n,p[0]),np.full(n,p[1]),ang,d)
 east,north=tr.transform(x,y)
 assert max(abs(np.hypot(east,north)-d))<1.e-6 and max(abs(dist(x,y,p)-d))<1.e-6
 assert min(abs(dist(x,np.roll(y,11),p)-d))>1.e-6
 speeds=rng.uniform(180.,260.,n);times=rng.uniform(-120.,120.,n)
 x2,y2,_=g.fwd(x,y,ang,speeds*times)
 assert max(abs(g.inv(x,y,x2,y2)[2]-np.abs(speeds*times)))<1e-6
 assert min(abs(g.inv(x,y,x2,y2)[2]-np.abs(speeds*np.roll(times,7))))>1.e-6
 print(n,'tests',flush=True)
def direct(q):
 turn,hd,_,v,_,_=q
 def sm(t):
  w=max(0.,min(1.,t));return (3-2*w)*w*w
 def rhs(t,y):
  lat=y[1];a,b=6378137.,6356752.314245
  c=np.hypot(a*np.cos(lat),b*np.sin(lat))
  h=np.deg2rad(296+(hd-296)*sm((t-turn+120)/240))
  s=(498+(v-498)*sm((t+1914.)/712.))*1852./3600.
  return s*np.sin(h)/(np.cos(lat)*(a*a/c+10700)),s*np.cos(h)/(a*a*b*b/(c**3)+10700)
 sol=solve_ivp(rhs,(-1914.,t0),np.deg2rad([95.7581,7.1558]),rtol=1e-12,atol=1e-14,method='DOP853',max_step=12.)
 assert sol.success
 return np.rad2deg(sol.y[:,-1])
def run():
 controls()
 for s in Path('frozen.txt').read_text().splitlines():
  h,name=s.split();assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
 obs=np.arange(t0-120,t0+121,1.)
 e.tt=obs
 gs=[e.Grid(x)for x in [2.,.2]]
 fits=e.read(root/'longwidth/fit.csv')+e.read(root/'uniformfit/results.csv')
 a={(r['site'],r['cal']):r for r in e.read(root/'longwidth/states.csv')}
 out=[]
 for r in fits:
  if r['mode']not in ['bend_speed','timings','joint']:continue
  z={k:float(v)for k,v in a[r['site'],r['cal']].items()if k in ['kt','hdg','h']}
  q=[float(r[k]) for k in ('turn','c0','c1','k0','k1','bend')]
  (u,v),(x,y)=[t.solve(z,q)for t in gs]
  d=dist(x,y,p);j=int(np.argmin(d));m=120
  alt=direct(q);err=g.inv(*alt,x[m],y[m])[2]
  dev=g.inv(u[m],v[m],x[m],y[m])[2]
  assert err<.1 and dev<2.
  out.append(dict(site=r['site'],wind=r['cal'],mode=r['mode'],lon=x[m],lat=y[m],km=d[m]/1000,sea=dist(x,y,sea)[m]/1000,high=dist(x,y,high)[m]/1000,nearest_km=d[j]/1000,offset_s=int(obs[j]-t0),error_m=err,step_m=dev))
 assert len(out)==153
 e.write('light',out)
 print('10700',p,'separation',size,'az',az)
 for mod in ['timings','bend_speed','joint']:
  rows=[r for r in out if r['mode']==mod]
  print(mod,[(k,round(min(r[k]for r in rows),5),round(max(r[k]for r in rows),5))for k in ('km','sea','high','nearest_km','offset_s','error_m','step_m')],flush=True)
if __name__=='__main__':run()
