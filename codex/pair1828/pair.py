from pathlib import Path
import os,sys
import numpy as np
from pyproj import Geod
r=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(r/k)for k in ('earlierarc','twocalls','cbias')]
import earlier as e,compare as c,bias
alt=10700.
geo=Geod(ellps='WGS84')
def lab():
 rng=np.random.default_rng(283534);n=4096
 t=rng.uniform(-1915.,-1900.,n);x=rng.uniform(94,98,n);y=rng.uniform(4,9,n);h=rng.uniform(9000,11500,n)
 v=rng.uniform(450,550,n);a=rng.uniform(280,320,n);b=rng.uniform(7,12,n)
 f=e.frequency(t,x,y,h,v,a,b)
 q=c.alt(t,x,y,h,v,a,b)
 assert max(abs(q-f))<.0001
 assert sum(abs(q-f[rng.permutation(n)])<.0001)<10
 # Ellipsoid, ground only, constant local velocity versus geodesic for an extrapolation of up to one second.
 dt=rng.uniform(-1.,1.,n)
 X,Y,_=geo.fwd(x,y,a,dt*v*e.K)
 shifted=[e.move(x[i],y[i],np.atleast_1d(dt[i]*v[i]*e.K*np.sin(a[i]*e.D)),np.atleast_1d(dt[i]*v[i]*e.K*np.cos(a[i]*e.D)),0.) for i in range(n)]
 sx,sy=np.array(shifted)[:,:,0].T
 assert max(geo.inv(sx,sy,X,Y)[2])<.003
 assert sum(geo.inv(sx,sy,X[rng.permutation(n)],Y)[2]<.003)<10
 z=rng.normal(0,8,(n,9))
 d,p,mah=bias.check(z[:,:7])
 for u in z[:,7:].T:
  residual=-u-d;mah+=residual**2/(p+49);d+=p*residual/(p+49);p*=49/(p+49)
 dd,pp,mm=bias.check(z)
 assert max(abs(dd-d))<1e-7 and abs(pp-p)<1e-7 and max(abs(mm-mah))<1e-7
 print('4096 synthetic joins, direct Doppler, permutation checks and Gaussian updates passed')
def run():
 lab()
 fits=[u for u in e.read(r/'longwidth/fit.csv')if u['mode']=='bend_speed']+e.read(r/'uniformfit/results.csv')
 states={(u['site'],u['cal']):{k:float(u[k])for k in ['x','y','h','kt','hdg']}for u in e.read(r/'longwidth/states.csv')}
 data={(u['km'],u['wind'],u['model']):u for u in e.read(r/'cbias/results.csv')if u['early']=='18:39:55.354'}
 fin={(u['site'],u['wind'],u['model']):u for u in e.read(r/'allchannels/common.csv')}
 assert len(fits)==len(data)==153
 t=e.start+np.array([-.096,8.904])
 e.tt=np.array([t[1],e.finish]);g=e.Grid(.5)
 dist=-.096*498*e.K;ang=np.deg2rad(296)
 xp,yp=e.move(e.x0,e.y0,np.array([dist*np.sin(ang)]),np.array([dist*np.cos(ang)]),alt)
 out=[]
 for f in fits:
  key=(f['site'],f['cal'],f['mode']);s=states[key[:2]];z=data[key];ft=fin[key]
  p=tuple(float(f[k])for k in ['turn','c0','c1','k0','k1','bend'])
  xx,yy=g.solve(s,p)
  assert np.linalg.norm(e.delta(xx[-1],yy[-1],s))<.1
  x=np.r_[xp,xx[0]];y=np.r_[yp,yy[0]]
  a,v,h=e.profile(t,s,p)
  assert a[0]==296 and v[0]==498 and h[0]==alt
  delay=e.timing(t,x,y,h)-[12500,12480]
  assert abs(delay[1]-float(f['t1828']))<1e-5
  base=np.array([float(z['early_error']),float(z['late_error']),*[float(f[k])for k in ('f1941','f2041','f2141','f2241')],float(ft['f0011'])])
  for b in (8,9,11):
   pred=e.frequency(t,x,y,h,v,a,b)
   assert max(abs(pred-c.alt(t,x,y,h,v,a,b)))<.0001
   err=pred-[144,143];d,pvar,mah=bias.check(np.r_[base,err][None,:])
   u=float(z['conditional_shift']);w=float(z['conditional_sd'])**2;pen=float(z['penalty'])
   for val in err:
    pen+=(val+u)**2/(2*(w+49));u-=w*(val+u)/(w+49);w*=49/(w+49)
   assert abs(d[0]-u)+abs(pvar-w)+abs(mah[0]/2-pen)<1e-7
   out.append(dict(site=f['site'],wind=f['cal'],model=f['mode'],afc=b,first_us=delay[0],second_us=delay[1],first_hz=err[0],second_hz=err[1],shift=d[0],sd=np.sqrt(pvar),penalty=pen))
 e.write('pair',out)
 for b in (8,9,11):
  w=[o for o in out if o['afc']==b]
  print('AFC',b)
  for k in ['first_us','second_us','first_hz','second_hz','shift','sd']:
   arr=[i[k]for i in w];print(k,min(arr),max(arr))
  print('timings spread',*[np.ptp([o['penalty']for o in w if o['model']=='timings' and o['wind']==k])for k in ('ERA5','R1','R2')])
if __name__=='__main__':run()
