from pathlib import Path
import sys,os
here=Path.cwd()
other=(here/'../../markgrid/src').resolve()
os.chdir(other)
sys.path.insert(0,str(other))
import rank as R
import grid as G
import numpy as np
from config import root
os.chdir(here)
sys.path.insert(0,str(root))
from src.engines import ARCS_2_TO_7,GAMMA_AIR,R_AIR,_ground_velocity_from_track as ground,_lat_lon_rates as rates
from src.physics import NCEPAtmosphere,predict_bto_bfo
atm=NCEPAtmosphere(str(root/'data/raw/ncep_r2_20140307_08.npz'))
packet=Path('../../../outputs/mh370/warmref/raw.txt').read_text()
assert '00:19:29.416 IOR-R600-0-36F8 182 23000' in packet
assert '00:19:37.443 IOR-R1200-0-36F6 -2 49660' in packet
start=ARCS_2_TO_7[-1].t_utc_hr
dt=8.027
g=9.80665
def bfo(t,a,b,h,e,n,w=0.):
 return predict_bto_bfo(start+t/3600,a,b,h,e,n,-w)[1]
def infer(t,a,b,h,e,n,measured,shift):
 level=bfo(t,a,b,h,e,n)
 k=(level-bfo(t,a,b,h,e,n,100))/100
 assert np.all((k>2)&(k<5))
 return (level+shift-measured)/k
def upper_loss(x,y,T,up):
 # Max integral of sink under rate limits +g downward and up*g upward
 tau=(y+up*g*T-x)/(g*(1+up))
 ok=(tau>=0)&(tau<=T)
 return np.where(ok,x*tau+g*tau**2/2+y*(T-tau)+up*g*(T-tau)**2/2,-np.inf)
def controls():
 rng=np.random.default_rng(171212)
 def draw(l,h):return rng.uniform(l,h,8192)
 a,b,h,e,n,w,shift=[draw(*q)for q in [(-36,-28),(91,102),(6000,12000),(-100,100),(-270,-180),(15,120),(-30,152)]]
 for t in (0,dt):
  obs=bfo(t,a,b,h,e,n,w)+shift
  out=infer(t,a,b,h,e,n,obs,shift)
  assert np.max(abs(out-w))<1e-9
  assert np.max(infer(t,a,b,h,e,n,bfo(t,a,b,h,e,n,-w)+shift,shift))<0
  assert np.max(infer(t,a,b,h,e,n,bfo(t,a,b,h,e,n)+shift,shift))<1e-9
 # Limit with arbitrary non-monotonic acceleration
 x=draw(70,120);y=draw(9,17);up=draw(.6,1.5);T=45-dt
 t=np.linspace(0,T,513)
 envelope=np.minimum(x[:,None]+g*t,y[:,None]+up[:,None]*g*(T-t))
 err=upper_loss(x,y,T,up)-np.trapezoid(envelope,t,axis=1)
 assert err.min()>-1e-8 and err.max()<.02
 assert np.isneginf(upper_loss(200,10,8,1))
 # Jensen bound for random air trajectories and impossible outward perturbations
 vx=rng.normal(size=(8192,3,10));vx*=270/np.linalg.norm(vx,axis=1,keepdims=True)
 assert np.all(np.linalg.norm(vx.mean(axis=2),axis=1)<=270)
 assert np.all(np.linalg.norm(vx[:,:,0]*1.001,axis=1)>270)
 print('8192 injection, sign, null, chord and envelope checks passed')
def sound(T):return np.sqrt(GAMMA_AIR*R_AIR*T)
def tas(fl,T):
 ratio=atm.fl_to_hpa(fl)/1013.25*(288.15/np.maximum(T,190))
 return 123.5/np.sqrt(np.maximum(ratio,.15))
def move(a,b,e,n,duration):
 da,db=rates(a,e,n)
 return a+da*duration,b+db*duration
stats=[];counts=[];rows=[]
def describe(j,key,arr):
 stats.append([j,key,*np.percentile(arr,[0,5,50,95,100])])
def check(j,A,B):
 a,b=A['arc7_lat'],A['arc7_lon'];p=A['p'];fl=p[:,4];h=fl*30.48;tr=np.deg2rad(p[:,2])
 u,v,T=atm.query(start,fl,a,b)
 ec,nc=ground(p[:,3]*sound(T),tr,u,v)
 mid=fl*15/16
 u,v,T=atm.query(start,mid,a,b)
 V=tas(mid,T)
 e,n=ground(V,tr+np.deg2rad(p[:,-1]),u,v)
 w=V/p[:,-2]
 a2,b2=move(a,b,e,n,dt)
 second=bfo(dt,a2,b2,h-dt*w,e,n,w)
 for name,mode in [('steady',bfo(0,a,b,h,e,n,w)),('switch',bfo(0,a,b,h,ec,nc))]:
  drop=mode-second
  describe(j,name+'_Hz',drop)
  assert np.all(drop<184-6-46-50)
 describe(j,'second_Hz',second)
 a,b=B['arc7_lat'],B['arc7_lon'];p=B['p'];fl=p[:,4];h=fl*30.48;tr=np.deg2rad(p[:,2]);rec=p[:,5];loss=h-rec*30.48
 u,v,T=atm.query(start,fl,a,b);V0=p[:,3]*sound(T);ec,nc=ground(V0,tr,u,v)
 r,s,temp=atm.query(start,rec,a,b)
 e,n=ground(.8*sound(temp),tr,r,s)
 ar,br=move(a,b,e,n,45.)
 z,t,Tr=atm.query(start+45/3600,rec*15/16,ar,br)
 Vr=tas(rec*15/16,Tr);wr=Vr/p[:,-2];Vf=np.hypot(Vr,wr)
 constant=np.hypot(e-r,n-s)
 assert np.max(abs(constant-.8*sound(temp)))<1e-8
 mean=np.hypot(e-(r+u)/2,n-(s+v)/2)
 chord=np.hypot(mean,loss/45)
 nominal=np.hypot(constant,loss/45)
 tail=np.hypot(mean-15,loss/45)
 drag=lambda ini,end,cap:(loss+(ini**2-end**2)/(2*g))/(45*cap)
 required=drag(V0,Vf,270)
 easy=drag(V0*.9,Vf+50,285)
 for key,val in [('still_recoverywind',nominal),('meanwind',chord),('tailwind',tail),('d_over_w',required),('easy_drag',easy),('v0',V0),('vf',Vf)]:describe(j,key,val)
 # Paired velocities for a shared transient and bias. Horizontal cruise components held fixed here.
 a2,b2=move(a,b,ec,nc,dt)
 ok1=np.zeros(len(a),bool);ok15=ok1.copy()
 for tag,common,diff in [('none',0,0),('mid',74,3),('high',130,6),('low_err',-38,0),('high_err',158,6)]:
  w1=infer(0,a,b,h,ec,nc,182,common+diff)
  w2=w1
  for _ in range(4):
   h2=h-dt*(w1+w2)/2
   w2=infer(dt,a2,b2,h2,ec,nc,-2,common)
  assert abs(bfo(dt,a2,b2,h-dt*(w1+w2)/2,ec,nc,w2)+common+2).max()<1e-6
  for key,val in [('first',w1),('second',w2),('accel_g',(w2-w1)/dt/g)]:describe(j,tag+'_'+key,val)
  for up,mask in [(1.,ok1),(1.5,ok15)]:
   mask|=(w1>=0)&(abs(w2-w1)<=g*dt)&(loss<=dt*(w1+w2)/2+upper_loss(w2,wr,45-dt,up))
 yield 'time1',ok1
 yield 'time15',ok15
 for cap in (270,285,310):
  for key,c in [('constant',nominal),('mean',chord),('favorable',tail)]:yield key+str(cap),c<=cap
 for lim in (.2,.3,.4,.5):
  yield 'energy'+str(lim),required<=lim
  yield 'joint'+str(lim),(chord<=270)&(V0<=270)&ok1&(required<=lim)
  yield 'easy'+str(lim),(tail<=285)&(V0*.9<=285)&ok15&(easy<=lim)
 for i in range(len(a)):rows.append([j,i,B['f'][i],loss[i],chord[i],required[i],int(ok1[i]),int(ok15[i])])
def run():
 controls()
 R.record('unguided',c=0)
 for j in range(5):
  A,B=[dict(np.load(other/f'seeds/s{j}_{i}.npz'))for i in range(2)]
  na,nb=len(A['p']),len(B['p'])
  lat,lon,chi=[np.r_[A[k],B[k]]for k in ('end_lat','end_lon','chi2_red')]
  ids=G.cKDTree(G.xyz(G.lo,G.la)).query(G.xyz(lon,lat))[1]
  px=G.dist[ids];py=np.sign(G.sat(lon,lat)-G.sat(G.lo[ids],G.la[ids]))*G.geo.inv(lon,lat,G.lo[ids],G.la[ids])[2]/1852
  weights=G.normal(np.exp(np.clip(-6*(chi-chi.min()),-30,0)))
  m=np.diff(G.ndtr((G.s[:,None]-px)/3),axis=0)
  n=np.diff(G.ndtr((G.d[:,None]-py)/3),axis=0).T
  full=np.arange(len(lat))<na
  variants={'base':np.ones(len(lat),bool),'full':full,'recover':~full}
  variants.update({k:np.r_[np.zeros(na,bool),mask]for k,mask in check(j,A,B)})
  for k,mask in variants.items():
   nroot=sum(len(np.unique(X['f'][I]))for X,I in [(A,mask[:na]),(B,mask[na:])])
   counts.append([j,k,na,nb,mask.sum(),nroot,weights[mask].sum()])
   if not mask.any():continue
   fine=(m*G.normal(weights*mask))@n
   if j==0 and k=='base':assert np.max(abs(fine-G.B))<1e-12
   R.record(f'{j}_{k}',b=fine)
 R.save('stats','seed metric min p05 median p95 max',stats)
 R.save('counts','seed test n_full n_recovery kept roots retained_glide_weight',counts)
 R.save('scores','case detection glide lat lon delta_km peak original_rank original_mass original_ten best_ten overlap no_bathy total_variation',R.results)
 R.save('records','seed row root height_loss_m chord_ms drag_min_270 time1 time15',rows)
if __name__=='__main__':run()
