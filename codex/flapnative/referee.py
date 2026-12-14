from diagnostic import *
from scipy.integrate import solve_ivp
# Use a separate scalar trilinear interpolator, adaptive integration and Euclidean chord check.
def tri(F,t,x,y):
 indices=[];fracs=[]
 for ax,q in zip(F.grid,[t,y,x]):
  k=int(np.searchsorted(ax,q,'right'))-1
  assert 0<=k<len(ax)-1
  indices.append(k);fracs.append((q-ax[k])/(ax[k+1]-ax[k]))
 a,b,c=indices;r,s,u=fracs;v=F.values
 def layer(a):
  p=(1-u)*v[a,b,c]+u*v[a,b,c+1]
  q=(1-u)*v[a,b+1,c]+u*v[a,b+1,c+1]
  return (1-s)*p+s*q
 return (1-r)*layer(a)+r*layer(a+1)
def independent(f):
 def rhs(t,z):
  x,y=z
  u,v=tri(f,t,x,y)+.012*tri(H.w,t,x,y)
  lat=np.deg2rad(y);term=1-6.69437999014e-3*np.sin(lat)**2
  return np.rad2deg([3600*u*term**.5/(6378137*np.cos(lat)),3600*v*term**1.5/(6378137*(1-6.69437999014e-3))])
 res=solve_ivp(rhs,(1/3,364),p[0],method='DOP853',rtol=1e-10,atol=1e-11,max_step=1.2)
 assert res.success
 return res.y[:,-1]
for k in [0,4]:
 tag=['previous','native'][k//4]
 expected=next(x for x in read('imagery')if x['grid']==tag and x['name']=='FD0078'and float(x['wind'])==.012)
 val=independent(model(k))
 miss=dist(val,H.coords[target]);sep=dist(val,[float(expected['lon']),float(expected['lat'])])
 print(tag,'adaptive miss km, difference from fixed km',miss,sep,flush=True)
 assert sep<.02 and abs(miss-float(expected['object19']))<.02
assert min(float(r['miss'])for r in read('imagery_stress')if r['grid']=='native')>150
