from checks import controls
from inputs import *
from certify import *
from functools import lru_cache
from hashlib import sha256
from scipy.interpolate import RegularGridInterpolator
import scipy
winds=lru_cache(None)(winds)

def data_checks():
 print('python',sys.version.split()[0],'numpy',np.__version__,'scipy',scipy.__version__)
 for f in [seed,weather,Path(ph.__file__),Path(en.__file__)]:
  print(f.name,sha256(f.read_bytes()).hexdigest())
 assert len(p)==2907 and len(np.unique(p,axis=0))==2907
 assert np.max(np.hypot(atm.u,atm.v))<61
 assert la.min()>-35.7 and la.max()<-30.3 and lo.min()>92 and lo.max()<98
 assert np.allclose(np.diff(atm.lat),2.5) and np.allclose(np.diff(atm.lon),2.5)
 assert np.array_equal(atm.p,[150.,200.,250.,300.,400.])
 assert all(abs(atm.fl_to_hpa(fl_knot(k))-k)<1e-9 for k in (200,250,300))
 assert atm.fl_to_hpa(450)<150 and atm.fl_to_hpa(0)>400
 assert atm.fl_to_hpa(fl0).min()>150 and atm.fl_to_hpa(fl1).max()<500
 # ensure positions, speeds, winds reproduce the authorized seed
 e,f,_=en.VectorizedRK4Engine(atm)._simulate_glide(t+T/3600,lat1,lon1,fl1,angle+np.deg2rad(delta),ld)
 miss=1000*ph.haversine_km(e,f,s['end_lat'],s['end_lon'])
 assert miss.max()<.25
 print('glide endpoint check max m',round(miss.max(),6))
 rng=np.random.default_rng(2332)
 for full in [False,True]:
  l,h=winds(full)
  ix=rng.integers(0,len(p),size=8192)
  fs=rng.uniform(0,450,len(ix)) if full else rng.uniform(fl1[ix],fl0[ix])
  samples=np.column_stack([rng.uniform(t,t+T/3600,len(ix)),np.clip(atm.fl_to_hpa(fs),150,400-1e-6),
                           la[ix]+rng.uniform(-.25,.25,len(ix)),lo[ix]+rng.uniform(-.25,.25,len(ix))])
  for j,g in enumerate([atm.u,atm.v]):
   val=RegularGridInterpolator((atm.t,atm.p,atm.lat,atm.lon),g)(samples)
   assert np.all((l[ix,j]<=val)&(val<=h[ix,j]))
 print('wind samples enclosed',2*8192)
 for k,vv in [('target_m',target),('loss_m',loss),('turn_deg',abs(delta)),('initial_horizontal_TAS',v0),('terminal_horizontal_TAS',v1)]:
  print(k,stats(vv))
 print('FL recovery above 400 hPa in pressure',int((atm.fl_to_hpa(fl1)>400).sum()))

def run(A=9.81,S=300,mode='normal',full=False,ground=False,save=False):
 x,y=endpoints(mode)
 l,h=winds(full)
 d=vec(ve,vn,loss/T)-(l+h)*.5
 r=(h-l)*.5+np.array([60.,2.,0])/T
 bearing=vec(np.sin(angle),np.cos(angle),0.)
 cap=S
 if ground:
  assert mode=='normal'
  x+=vec(*w0[:2],0.)-(l+h)*.5
  y+=vec(*w1[:2],0.)-(l+h)*.5
  r=np.broadcast_to(np.array([60.,2.,0])/T,d.shape)
  cap+=np.max(norm((h-l)*.5))
 assert S<=400 and np.all(norm(x)<=cap) and np.all(norm(y)<=cap)
 scalar,best=optimize(d,r,x,y,A*T,cap,bearing,240,12)
 amin=rms_min(d,r,x,y)/T
 assert np.all(np.isfinite(best))
 gap=best*T
 joint=(gap>1)
 close=abs(delta[~joint])
 print(A,S,mode,'full' if full else 'bounded','ground' if ground else 'air',
       'excluded RMS cone combined',int((amin>A+.0001).sum()),int((scalar*T>1).sum()),int(joint.sum()),
       'median gap m',round(np.median(gap),3),'max retained turn deg',round(close.max(),3) if len(close) else None,flush=True)
 if save:
  print('acceleration lower bound m/s2',stats(amin),'gap m',stats(gap))
  for q in [1,10,100,500,1000,3000]: print('gap >',q,int((gap>q).sum()))
  print('excluded at turn >=45',int(joint[abs(delta)>=45].sum()),'of',int((abs(delta)>=45).sum()))
  alt=optimize(d,r,x,y,A*T,cap,bearing,450,20)[1]*T
  print('fine dual exclusions',int((alt>1).sum()),'either',int(((alt>1)|joint).sum()))
  np.savetxt('certificates.csv',np.column_stack([np.arange(len(p)),target,loss,delta,amin,scalar*T,gap,alt,target-gap]),
             delimiter=',',header='index,target_m,loss_m,turn_deg,RMS_min_mps2,cone_gap_m,dual_gap_m,fine_gap_m,dual_upper_m',fmt='%.8f',comments='')
 return gap
if __name__=='__main__':
 controls()
 data_checks()
 run(save=True)
 for A in (4.905,7.3575,9.81,12.2625,14.715,19.62,24.525):
  for S in (280,300,340):
   if A!=9.81 or S!=300:run(A,S)
 for mode in ('midpoint','noturn','fast','level','dive'):run(mode=mode)
 run(full=True)
 run(ground=True)
