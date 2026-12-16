from normal import *
from support import limits
from scipy.optimize import brentq
from scipy.integrate import quad
from pyproj import Geod
from math import erf
def check_input():
 rng=np.random.default_rng(370)
 L=rng.uniform(-40,-25,4096);H=rng.uniform(0,40000,4096);b=curve(L,H)
 tf=Transformer.from_crs(4979,4978,always_xy=True)
 xyz=np.array(tf.transform(b,L,.3048*H))*.001
 sat=tr.SAT_EPHEM.pos_vel_km(stamp)[0]
 calc=(np.linalg.norm(xyz.T-sat,axis=1)+np.linalg.norm(sat-tr.GES_PERTH_ECEF_KM))*2.e6/299792.458-495679.
 print('ECEF forward error',max(abs(calc-18400)))
 assert max(abs(calc-18400))<1e-7
 assert max(abs(b[:80]-np.array([tr.arc_lon_for_lat(6,a,h)for a,h in zip(L[:80],H[:80])])))<1.e-6
 assert (sgn(L,ref(L)+.02)>0).all() and (sgn(L,ref(L)-.02)<0).all()
 # Invert the integer boundaries at 128 held latitudes.
 residuals=[]
 for l in L[:128]:
  z=limits(l);ix=np.nonzero(p['off_edges'])
  residuals.extend((sgn(np.full(16,l),z[ix])-p['off_edges'][ix]).tolist())
 print('signed edge error',max(abs(np.array(residuals))))
 assert max(abs(np.array(residuals)))<1.e-7
def check_sweep():
 atm=RealAtmosphere2014();igrf=tr.IGRF2014Declination()
 r=[]
 for x in read('endpoints'):
  if x['passed']!='1':continue
  q=sweep[int(x['j'])]
  z=tr.integrate_trajectory(atm,igrf,q['mode'],q['steer_deg'],q['fl_cmd'],q['speed_mode'],q['mach_cmd'],time(q['t_fmt_utc']))
  a,b=z.lat_arc7,z.lon_arc7;err=z.bto_res_us[-1];nm=sgn(a,b)
  r.append(dict(j=x['j'],lat=a,lon=b,actual_nm=nm,nominal_nm=sgn(a,curve(a,q['fl_cmd']*100)),residual=err,round_diff=err-float(x['error_us']),within_43us=abs(err)<=43,prior=abs(float(x['error_us']))<=43))
 wr('replay_paths',r)
 print('rounded command replay',len(r),sum(q['within_43us']for q in r),max(abs(q['round_diff'])for q in r),np.median([q['actual_nm']for q in r]))
 assert len(r)==37 and all(q['within_43us']==q['prior']for q in r)
def check_transfer():
 # Use an independent spherical direct geodesic with midpoint quadrature for each Gaussian bin.
 globe=Geod(a=R*1000,b=R*1000)
 out=[]
 for m in [1,2,3]:
  sd=45 if m==3 else 10
  prior=p['r%d_prior'%m];row=prior.sum(1)
  n=64;k=128
  anchors=(lat[:,None]+.25*((np.arange(n)+.5)/n-.5)).ravel()
  origin=curve(anchors,20000)
  direct=globe.inv(origin,anchors,curve(anchors+.00001,20000),anchors+.00001)[0]+90.
  v=block(n,sd,None);refmodel=np.einsum('i,ijk->jk',row,v)
  gridmass=np.zeros((60,16))
  worst=0.
  # Exclude bins having negligible probability for speed only if zero.
  for j in range(16):
   vals=off[j]+5*((np.arange(k)+.5)/k-.5)
   weights=norm(np.exp(-.5*(vals/sd)**2))*prior[:,j].sum()
   a,b,c=globe.fwd(np.repeat(origin,k),np.repeat(anchors,k),np.repeat(direct,k),np.tile(vals,len(anchors))*1852.)
   measured=sgn(b,a)
   worst=max(worst,np.max(abs(measured-np.tile(vals,len(anchors)))))
   J=np.floor((measured+40)/5).astype(int)
   I=np.floor((-25-b)*4).astype(int)
   good=(I>=0)&(I<60)&(J>=0)&(J<16)
   wt=(np.repeat(row/n,n)[:,None]*weights).ravel()
   gridmass+=np.bincount((16*I+J)[good],wt[good],minlength=960).reshape(60,16)
  base=norm(refmodel*(1-p['pod_eff']));tested=norm(gridmass*(1-p['pod_eff']))
  v=abs(base-tested).sum()/2
  print('normal',m,worst,v,peak(base),peak(tested))
  out.append(dict(m=m,max_offset_error=worst,tv=v,same=peak(base)==peak(tested),baseline=base.max(),direct=tested.max()))
  assert v<.012 and peak(base)==peak(tested)
 wr('direct_normal',out)
def check_switch():
 i=np.where(lat==-34.375)[0][0];j=1;l=15
 def probability(u,mu):
  return quad(lambda d:np.exp(-.5*((d-mu)/45)**2),off[u]-2.5,off[u]+2.5)[0]*(1-p['pod_eff'][i,u])
 mu=brentq(lambda u:probability(j,u)-probability(l,u),0.,5.)
 h=brentq(lambda h:shortest(lat[i],curve(lat[i],h))-mu,0,40000)
 s=brentq(lambda dt:shortest(lat[i],curve(lat[i],20000,delta=dt))-mu,0,43)
 print('quadrature and WGS84 crossover',mu,h,s)
 for x in read('switches'):
  assert abs(float(x['diff']))<1e-8 and int(x['larger'])==0
  if x['m']=='3' and x['step']=='20'and x['kind']=='nm':assert abs(mu-float(x['value']))<1e-7
if __name__=='__main__':
 check_input();check_sweep();check_switch();check_transfer()
