import numpy as np
from force import unit
from scipy.interpolate import CubicHermiteSpline
def predict(t,x,y,h,v):
 sat=CubicHermiteSpline([-600.,0.],[[18177500.,38051700.,440000.],[18178400.,38050800.,390500.]],[[1.60,-1.51,-81.88],[1.5,-1.58,-83.21]])
 s=sat(t-30.584);sv=sat(t-30.584,1)
 x,y=np.deg2rad([x,y]);a=6378137.;e2=.0066943799901413165
 c=np.cos(y);r=np.sin(y)
 e=np.array([-np.sin(x),np.cos(x),0])
 u=np.array([c*np.cos(x),c*np.sin(x),r]);n=np.cross(u,e)
 rN=a/np.sqrt(1-e2*r*r)
 nominal=rN*u-[0,0,e2*rN*r]
 ground=nominal+h*u
 ideal=42164000*np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0])
 station=np.array([-2368800.,4881100.,-3342000.])
 horiz=v[0]*e+v[1]*n
 c=299792458.
 delay=(np.linalg.norm(s-ground)+np.linalg.norm(s-station))*2.e6/c-495679
 freq=112+(1646652500*(unit(s-ground)@(horiz+v[2]*u-sv)-unit(ideal-nominal)@horiz)-3615152500*unit(s-station)@sv)/c
 return delay,freq
def gate(p):
 out=0.
 for a,b,s,t in [(18400,18380,63.,43.),(18422,18387,94.,30.)]:
  z=(np.array(p)-[18040,252,a,182,b,-2])/[29,7,s,13,t,13]
  out=max(out,*abs(z),abs((z[2]/s+z[4]/t)/np.hypot(1/s,1/t)))
 return out
def radio_test():
 rng=np.random.default_rng(4717)
 n=4096;x,y,h,v=rng.uniform([-180,-70,0,-15],[180,70,2500,15],(n,4)).T
 slopes=[]
 for i in range(n):
  lo=predict(0,x[i],y[i],h[i],[50,-70,-v[i]])
  hi=predict(0,x[i],y[i],h[i],[50,-70,v[i]])
  lengths=[predict(0,x[i],y[i],h[i]+d,[0,0,0])[0]for d in [-25,25]]
  assert lo[0]==hi[0]
  slopes.append([hi[1]-lo[1],-(lengths[1]-lengths[0])/50*1646.6525*v[i]])
 a,b=np.array(slopes).T
 assert max(abs(a-b))<1e-5 and (abs(a-b[rng.permutation(n)])<1e-5).sum()<10
 print(n,'Doppler derivative injections checked')
