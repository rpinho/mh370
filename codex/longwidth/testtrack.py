from pathlib import Path
import os,sys,math
import numpy as np
from pyproj import Geod,Transformer
from concurrent.futures import ProcessPoolExecutor
base=Path(os.environ['BASE']).resolve()
sys.path[:0]=[str(base/'earlierarc'),str(base/'locationwidth')]
import earlier as e
import verify as v
import polar as a
assert Path(v.__file__).parent==base/'earlierarc'
geo=Geod(ellps='WGS84')
def gate(d):
 return bool(d['closure_m']<.1 and max(abs(d['t1828']),d['tmax'])<=29 and max(abs(d['f1839']),abs(d['f2314']),d['fmax'])<=7)
def controls():
 rng=np.random.default_rng(744);n=4096
 xf=Transformer.from_crs(4979,4978,always_xy=True)
 x=rng.uniform(90,99,n);y=rng.uniform(-36,-30,n);h=rng.uniform(2000,11000,n)
 sat=e.SAT(e.finish)
 ref=2e6*(np.linalg.norm(np.array(xf.transform(x,y,h)).T-sat,axis=1)+np.linalg.norm(sat-e.perth))/299792458-495679
 assert max(abs(ref-e.timing(e.finish,x,y,h)))<1e-6
 # A random paired endpoint should practically never pass the closure tolerance.
 wrong=rng.permutation(n)
 assert sum(abs(ref-e.timing(e.finish,x[wrong],y[wrong],h))<29)<140
 kt=rng.uniform(150,520,n);hd=rng.uniform(0,360,n);wx,wy=rng.uniform(-27,27,(2,n))
 u,w=kt*e.K*np.sin(hd*e.D)+wx,kt*e.K*np.cos(hd*e.D)+wy
 assert max(abs(np.hypot(u-wx,w-wy)/e.K-kt))<1e-8
 # Inject 4096 arrival routes with known position, heading, speed and time.
 for i in range(n):
  d=dict(x=x[i],y=y[i],h=h[i],hdg=np.arctan2(u[i],w[i])/e.D%360,kt=np.hypot(u[i],w[i])/e.K)
  p=(-1400.,188.,181.,451.,459.,7200.)
  hdg,speed,height=e.profile(e.finish,d,p)
  assert abs(hdg-d['hdg'])+abs(speed-d['kt'])+abs(height-d['h'])<1e-7
  assert np.linalg.norm(e.delta(x[i],y[i],d))<1e-6
  if wrong[i]!=i: assert np.linalg.norm(e.delta(x[wrong[i]],y[wrong[i]],d))>.1
  r=dict(closure_m=.04,t1828=17.,tmax=27.,f1839=-5.,f2314=6.,fmax=6.99)
  assert gate(r)
  r[list(r)[i%6]]=31
  assert not gate(r)
 print(n,'synthetic joins, offsets and gates passed',flush=True)
def arrivals():
 from contextlib import chdir
 with chdir(base/'locationwidth'):winds=a.winds()
 assert set(winds)=={'still','ERA5','R1','R2'}
 tr,diag=a.build(200,217,step=.1,poststep=.15,hold_override=34,slope=1.)
 assert diag[-1]
 t,h,v,hd,_,_,sink=tr[0];assert abs(t+509.488)<1e-6 and abs(sink)<1e-5
 out=[]
 for k in range(-40,41,5):
  p=geo.fwd(*a.sites['13102'],48,k*1000.)[:2]
  for wind in ('ERA5','R1','R2'):
   signal,states=a.fly(winds[wind],p,tr,np.array([275.]),skip=1,passes=3)
   x,y,wx,wy=states[0,0];u=v*e.K*np.sin((hd+275)*e.D)+wx;w=v*e.K*np.cos((hd+275)*e.D)+wy
   kt=np.hypot(u,w)/e.K;ang=np.arctan2(u,w)/e.D%360
   score=max(a.score(signal,m)[0]for m in ('DST','alternative'))
   assert score<=1
   assert abs(e.frequency(e.finish,x,y,h,kt,ang,-38)-signal[0,1])<.0001
   assert abs(e.timing(e.finish,x,y,h)-signal[0,0])<.0001
   out.append(dict(site=k,sec=200,cal=wind,x=x,y=y,h=h,hdg=ang,kt=kt,score=score,lon=p[0],lat=p[1]))
 return out
def one(args):
 z,mode,omit=args
 r=e.table(z,mode,omit=omit)
 # The old validation module assumes all bend_speed fits pass by construction.
 # Rename only the label in its input so that it can return failures too.
 q=v.check(0,dict(r,mode='blind'),z)
 assert q['t_delta_us']<.001 and q['f_delta_hz']<.001
 return {**r,'check_m':q['closure_m'],'max2314':q['max2314'],'pass':int(gate(r) and q['closure_m']<.1),
 'held':r['t'+['1941','2041','2141','2241'][omit]] if omit is not None else None}
if __name__=='__main__':
 controls();zs=arrivals();e.write('states',zs)
 for tag,variants in [('fit',[(mode,None)for mode in ('fixed','bend','bend_speed')]),('hold',[('bend_speed',i)for i in range(4)])]:
  with ProcessPoolExecutor(4)as pool:
   res=[]
   for row in pool.map(one,[(z,m,o)for z in zs for m,o in variants]):
    res.append(row)
    if len(res)%15==0:print(tag,len(res),sum(r['pass']for r in res),flush=True)
  e.write(tag,res)
