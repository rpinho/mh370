from audit import *
from scipy.optimize import brentq,minimize_scalar
from trajectory_bto import SAT_EPHEM,_ground_vel_from_steering
g=early.g
def prehold(d,shift=0,step=8):
 birth=secs(d['hold_start_utc'])+shift
 direct=d['pre_track_deg'];origin=starts['published']
 def f(t,p):
  x=max(0.,min(1.,(t-birth+180)/180))
  d1=6*x*(1-x)/180
  w=x*x*(3-2*x)
  fl=350+w*(d['cruise_fl']-350)
  vz=d1*(d['cruise_fl']-350)*30.48
  u,v,T,_=atm.sample(t,fl,*p)
  V=math.sqrt((.84+(d['cruise_mach']-.84)*w)**2*GAMMA_AIR*R_AIR*T-vz*vz)
  e,n=_ground_vel_from_steering('const_true_track',direct,V,u,v,0.)[:2]
  return np.degrees([n,e/math.cos(math.radians(p[0]))])/(1000*R_EARTH_MEAN_KM)
 z=solve_ivp(f,(start,birth),origin,rtol=1e-10,atol=1e-10,method='DOP853',max_step=step)
 assert z.success
 return birth,z.y[:,-1]
def closest(p,j,feet,db=0,tol=29):
 # Nearest point on the first allowed burst-time contour, in the sea-level WGS84 distance metric.
 goal=early.obs[j]-db-tol
 def pred(y,x):return predict_bto_us(times[j],y,x,feet)
 if pred(*p)>=goal:raise RuntimeError('entry already reaches lower bound')
 def across(bearing,metres):
  x,y,_=g.fwd(*p[::-1],bearing,metres)
  return y,x
 def diff(metre,bearing):return pred(*across(bearing,metre))-goal
 def root(bearing):return brentq(diff,0,600000,args=(bearing,))
 # Scan the tangent direction and refine the radial crossing.
 compass=np.arange(360)
 x,y,_=g.fwd(np.full(360,p[1]),np.full(360,p[0]),compass,np.full(360,165000.))
 partial=early.length(early.xyz(x,y,feet*.3048)-early.S[j])
 mid=compass[np.argmax(partial)]
 best=minimize_scalar(root,bounds=(mid-8,mid+8),method='bounded')
 r=best.fun
 assert best.success and abs(diff(r,best.x))<1e-7 and r<300000
 q=across(best.x,r)
 x,y,_=g.fwd(np.full(360,p[1]),np.full(360,p[0]),compass,np.full(360,r))
 assert max(early.length(early.xyz(x,y,feet*.3048)-early.S[j]))<=early.length(early.xyz(*q[::-1],feet*.3048)-early.S[j])+.01
 return r,q,best.x
def run():
 xs=[]
 for key,d in tracks.items():
  for source in ['reported','continuous']:
   t,p=(secs(d['hold_start_utc']),np.array([d['hold_entry_lat'],d['hold_entry_lon']])) if source=='reported' else prehold(d,float(controls[0]['entry_delay']) if key==tag else 0.)
   for j in [5,7]:
    for alt in [35000,29500,39000]:
     for db in [-20,0,20]:
      for tol in [0,29,58]:
       r,q,az=closest(p,j,alt,db,tol)
       xs.append(dict(branch=key,source=source,entry_sec=t,entry_lat=p[0],entry_lon=p[1],utc=measure[j]['clock'],height_ft=alt,db=db,tol=tol,km=r/1000,lower_kt=r/(t-times[j])/early.k,near_lat=q[0],near_lon=q[1],bearing=az))
       if source=='continuous' and alt==35000 and db==0 and j==7:print(key,tol,round(r/1000,2),round(xs[-1]['lower_kt'],1),np.round(q,4))
 save('geometry',xs)
 print('18:28:14.904 main')
 for row in xs:
  if row['branch']==tag and row['source']=='continuous' and row['utc']==measure[7]['clock'] and row['db']==20:print(row['height_ft'],row['tol'],round(row['lower_kt'],2))
if __name__=='__main__':run()
