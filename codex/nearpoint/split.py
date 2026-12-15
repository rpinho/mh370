"""Place solution boundaries at both turn knots. Preserve the 0.096 s backward extrapolation."""
import light as L
import numpy as np
from math import sin,cos,sqrt
def route(t,p,h):
 def velocity(s,q):
  v,a=L.velocity(s,p);lat=q[1]
  e2=1-(6356752.314245/6378137)**2
  n=6378137/sqrt(1-e2*sin(lat)**2)
  return v*L.K*sin(a*L.rad)/cos(lat)/(n+h),v*L.K*cos(a*L.rad)/(n**3/6378137**2*(1-e2)+h)
 q=np.array([L.x0,L.y0])*L.rad
 b=p[3];k=b+L.dt
 assert L.start<b<k<t[-1]
 positions=np.full((2,len(t)),np.nan)
 for left,right in ((L.start,b),(b,k),(k,t[-1])):
  take=(t<=right)&((t>left)|(left==L.start))
  z=L.solve_ivp(velocity,(left,right),q,method='DOP853',dense_output=True,rtol=1e-12,atol=1e-14)
  assert z.success
  if take.any():positions[:,take]=z.sol(t[take])
  q=z.y[:,-1]
 assert np.isfinite(positions).all()
 return positions/L.rad
