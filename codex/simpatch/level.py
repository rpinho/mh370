from bounds import *
from smooth import cells
def floor(ep='spline',bt=500):
 # second burst site is south of 24.9 deg with at most 4 km motion south/north
 s,v=sat(ep)
 r=C*.5e-6*(495679+18400+bt)-norm(s[0]-peri)+4000+norm(s[1]-s[0])
 min_uz=(s[1,2]+6330000*np.sin(np.deg2rad(24.9)))/r
 assert v[1,2]<0 and 0<min_uz<1
 return 112-L*(s[1]-peri)@v[1]/norm(s[1]-peri)+K*(abs(v[1,2])*min_uz-norm(v[1,:2]))
def lower(u,ep='spline',bt=500):
 c=constants(ep,bt)
 return floor(ep,bt)-c['hor']*norm(u[...,:2])+np.minimum((c['lo']-c['dz'])*u[...,2],(c['hi']+c['dz'])*u[...,2])
def run():
 out=[]
 for ep in ('spline','linear'):
  print(ep,'base floor',floor(ep))
  c=constants(ep,500)
  for i,p in dataset():
   for m in ['w1','w2','w4','pchip','cubic']:
    a,b,v,u=cells(p,m,lag)
    rem=len(p)-1-a-lag
    z=lower(u,ep).min(axis=1)
    lo,hi=envelope(v-u,u,c)
    for noise,need in [(0,184),(13,152),(28,132)]:
     mask=(z-noise<=-2)&(hi.max(axis=1)>=need)
     out.append(dict(ephem=ep,case=i,method=m,noise=noise,
       possible=int(mask.any()),max_remain=round(rem[mask].max(initial=-1),5),
       long_lower=round(z[rem>=496.75].min(initial=9999)-noise,5)))
  z=[r for r in out if r['ephem']==ep]
  for noise in (0,13,28):
   a=[r for r in z if r['noise']==noise]
   print(noise,'possible',sorted({r['case']for r in a if r['possible']}),'max remain',max(r['max_remain']for r in a),'long min Hz',min(r['long_lower']for r in a))
 save('level',out)
 # Independent of any interpolation. Evaluate each possible second-burst containing cell.
 rows=[]
 for ep in ('spline','linear'):
  c=constants(ep,500)
  for i,p in dataset():
   u=np.diff(p,axis=0)
   rem=len(p)-1-np.arange(len(u))
   for cutoff in (0,496.75):
    ok=(rem>=cutoff)&(np.arange(len(u))>=8)
    if not ok.any():continue
    for rounding in (0,1):
     pen=rounding*(c['hor']*4*np.sqrt(2)+(c['hi']+c['dz'])*.3048)
     minf=lower(u[ok],ep).min()-pen
     factor=np.hypot(c['hor'],c['hi']+c['dz'])/2
     rows.append(dict(ephem=ep,case=i,cutoff=cutoff,rounding=rounding,minimum=round(minf,6),
      **{'accel_'+str(k):round(max(0,(minf-k+2)/factor),6)for k in (0,13,28)}))
 save('levelhidden',rows)
 for group in ('long','low'):
  z=[r for r in rows if (r['cutoff']>0 if group=='long' else r['case'] in [1,2,7,8,9])]
  print(group,'minimum level, acceleration by noise (0,13,28)',*[min(r[k]for r in z)for k in ('minimum','accel_0','accel_13','accel_28')])
if __name__=='__main__':run()
