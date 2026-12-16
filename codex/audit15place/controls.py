import numpy as np,csv,os
from scipy.optimize import least_squares
from concurrent.futures import ProcessPoolExecutor
import route,overpass
centre=overpass.target
def loc(km,angle):
 a,b=np.radians(centre)
 t=np.radians(angle);r=km/overpass.R_EARTH_MEAN_KM
 lat=np.arcsin(np.sin(a)*np.cos(r)+np.cos(a)*np.sin(r)*np.cos(t))
 lon=b+np.arctan2(np.sin(t)*np.sin(r)*np.cos(a),np.cos(r)-np.sin(a)*np.sin(lat))
 return np.degrees([lat,lon]) if km else np.array(centre)
def one(job):
 km,angle=job
 target=loc(km,angle)
 assert abs(overpass.miss(target)-km*1000)<.01
 d=route.tracks['image_35.6S']
 def objective(x):
  p,_=overpass.model(dict(d,offset=x[0],straight_leg_min=d['straight_leg_min']+x[1]/60),180,limit=15,command=24.4)
  return (p[:2]-target)*[111195,110700]
 def jac(x):
  return np.array([(objective(x+h)-objective(x-h))/.02 for h in [.01*np.array([1,0]),.01*np.array([0,1])]]).T
 r=least_squares(objective,[0.,0.],jac=jac,bounds=(-15,15),max_nfev=30)
 assert r.success
 rows=[]
 for z in np.arange(-10,10.25,.5):
  v=route.run(d,180,*r.x,60,exitshift=z,command=24.4,goal=target)
  rows.append([km,angle,*target,*r.x,z,*v[:6]])
 best=min(rows,key=lambda q:q[8])
 check=route.run(d,180,*r.x,10,exitshift=best[6],command=24.4,goal=target)
 true=route.run(d,180,*r.x,10,exitshift=best[6],command=24.4,goal=centre)
 assert np.max(abs(check[1:]-true[1:]))<1e-8
 assert abs(check[0]-best[7])<.1 and abs(check[1]-best[8])<.001
 assert np.ptp([q[7] for q in rows])<.25
 if km==0:assert abs(check[1]-29.96648)<.001
 print(km,angle,round(best[7],1),round(best[8],3),flush=True)
 return rows,[*best,check[0],true[0],check[1]]
if __name__=='__main__':
 jobs=[(0,0)]+[(r,t)for r in [.75,1.5,3.]for t in range(0,360,45)]
 with ProcessPoolExecutor(max_workers=int(os.getenv('WORKERS','4'))) as pool,open('full.csv','w') as f,open('best.csv','w') as g:
  a,b=csv.writer(f),csv.writer(g)
  keys='km angle lat lon entry_delay leg_delay duration_delay target_m rms_us rms_hz fuel_proxy arc7_lat arc7_lon'.split()
  a.writerow(keys);b.writerow(keys+['tight_m','to_centre_m','tight_us'])
  for rows,best in pool.map(one,jobs):
   a.writerows(rows);b.writerow(best);f.flush();g.flush()
