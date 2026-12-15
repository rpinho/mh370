"""Fixed history experiment. Change only the duration of a turn after the observed bursts."""
from pathlib import Path
import json, csv, sys
sys.path.insert(0,'../dynamics')
from glide import Model,GEO,DELTA,SITES,bank,calibrate,epochs,aero,trace,simulate,G,D,K,m,np,solve_ivp
from solve import frequency
import pyproj
from scipy.spatial.distance import pdist
root=Path('../dynamics')
q=Model(**json.load(open(root/'parameters.json')))
with open(root/'witness.csv') as stream:
 initial=next(r for r in csv.DictReader(stream) if r['site']=='A')
assert initial['all_three']=='True'
x0,y0,ref=[float(initial[key]) for key in ('first_lon','first_lat','hold_s')]
angle=epochs(q,calibrate(q))
def integrate(hold,step=2.5):
 # Propagate forward in geodetic coordinates with a different integrator from the inverse fit.
 def rhs(t,z):
  h,v,chi,lat,lon=z
  g,dg=angle(t)
  roll=bank(q,t,hold)
  load,cl,drag=aero(q,h,v,g,dg,roll)
  ecc=6.6943799901413165e-3
  base=1-ecc*m.sin(lat)**2
  n=6378137/base**.5
  merid=n*(1-ecc)/base
  u=v*m.cos(g)*m.sin(chi)+q.east
  w=v*m.cos(g)*m.cos(chi)+q.north
  return [-v*m.sin(g),G*(m.sin(g)-drag),G*load*m.sin(roll)/v/m.cos(g),w/(merid+h),u/(n+h)/m.cos(lat)]
 def stop(t,z):return z[0]
 stop.terminal=True
 out=solve_ivp(rhs,(0,1100),[q.h,q.tas*K,q.heading*D,y0*D,x0*D],events=stop,dense_output=True,
               max_step=step,method='RK45',rtol=1e-10,atol=1e-10)
 assert out.success and abs(out.y[0,-1])<1e-5
 return out
def summarize(hold):
 r=integrate(hold)
 b=r.sol(DELTA)
 end=r.y[:,-1]
 lon,lat=end[4]/D,end[3]/D
 a_site=GEO.inv(lon,lat,*SITES['A'])[2]
 r0=simulate(q,hold,step=2.)
 f=frequency(q,r0,(x0,y0),(b[4]/D,b[3]/D))
 data=trace(q,hold,r0,.5)
 assert abs(r.t[-1]-r0.t[-1])<.01
 assert abs(b[4]/D-float(initial['second_lon']))<1e-6 and abs(b[3]/D-float(initial['second_lat']))<1e-6
 assert max(abs(f[i][2]-float(initial[k])) for i,k in enumerate(['first_Hz','second_Hz']))<.01
 assert data[:,12].max()<330 and data[:,11].max()<.85 and data[:,9].min()>.1 and data[:,9].max()<2 and data[:,10].max()<1.2
 row=[hold,hold-ref,lon,lat,a_site/1000,r.t[-1],end[2]/D,data[:,9].min(),data[:,9].max(),data[:,12].max(),data[:,11].max(),data[:,10].max(),f[0][2],f[1][2]]
 return row,r
def main():
 rows=[];branches=[]
 for hold in sorted(set([float(t) for t in range(81)]+[ref+x for x in [-10,-5,-1,0,1,5,10]])):
  row,r=summarize(hold)
  rows.append(row)
  if hold in (0,20,ref,60,80):
   t=np.r_[np.arange(0,r.t[-1],1.),r.t[-1]]
   val=r.sol(t)
   branches.extend(zip(np.repeat(hold,len(t)),t,val[4]/D,val[3]/D,val[0],val[1]/K,val[2]/D))
   print(np.round(row[:7],4),flush=True)
  if hold in (0,ref,80):
   v=integrate(hold,.5).y[:,-1]
   assert GEO.inv(row[2],row[3],v[4]/D,v[3]/D)[2]<1
  if hold==ref:assert row[4]<.001
 for name,fields,records in [('endpoints','hold_s delta_s lon lat offset_km duration_s final_heading_deg min_g max_g max_KCAS max_Mach max_CL first_Hz second_Hz',rows),('branches','hold_s time_s lon lat height_m speed_kt heading_deg',branches)]:
  with open(name+'.csv','w') as f:
   w=csv.writer(f);w.writerow(fields.split());w.writerows(records)
 for j,a in enumerate(rows):
  for b in rows[j+1:]:
   if j==0 and b==rows[-1]: print('extreme separation km',GEO.inv(*a[2:4],*b[2:4])[2]/1000)
if __name__=='__main__': main()
