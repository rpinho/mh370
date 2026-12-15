"""Independent midpoint integrator in geodesic coordinates. No import of primary trajectory functions."""
from pathlib import Path
import numpy as np,csv,re,math
from pyproj import Geod
from scipy.interpolate import interpn
g=Geod(ellps='WGS84')
curr=np.load('velocity.npz')
u=curr['uv']
assert u.shape==(2,126,126,176)
spot=Path('spot.txt').read_text()
checks=np.array([[int(x) for x in s.split(', ')] for s in re.findall(r'^\[.\]\[0\]\[.\], (.*)$',spot,re.M)])
assert np.array_equal(checks.reshape(2,2,2,2),u[:,::60,56:81:24,65:149:83][:,:2])
def wind(f):
 data=Path(f).read_text().splitlines()
 rows=[r for r in data if r.startswith('[')]
 a=np.array([[float(x) for x in r.split(', ')[1:]] for r in rows]).reshape(65,10,11)
 axes=[list(map(float,data[j+1].split(', '))) for j,r in enumerate(data) if r.endswith(('.lat[10]','.lon[11]'))]
 return axes,a
target=next(r for r in csv.DictReader(open('objects.csv')) if r['id']=='PHR4_19')
pt=next(r for r in csv.DictReader(open('points.csv')) if r['name']=='FD0078')
for ext,dist in [('',.754094),('2',6.668148)]:
 ax,x=wind('uwnd'+ext+'.txt');_,y=wind('vwnd'+ext+'.txt')
 w=np.stack((x,y),axis=2+1)
 def sample(data,axes,t,p):
  # cell indices and linear fractions in the native coordinates
  vals=[];idx=[]
  for dim,q in zip(axes,[t,p[1],p[0]]):
   k=int(np.searchsorted(dim,q)-1);idx.append(k)
   assert 0<=k<len(dim)-1
   f=(q-dim[k])/(dim[k+1]-dim[k])
   vals.append(np.array([1-f,f]))
  h,i,j=idx
  return np.einsum('i,j,k,ijkl->l',*vals,data[h:h+2,i:i+2,j:j+2])
 ocean=u.transpose(1,2,3,0)*.001
 ca=[curr[key] for key in ('t','y','x')];wa=[np.arange(0,385,6),ax[0][::-1],ax[1]]
 def velocity(t,p):return sample(ocean,ca,t,p)+.012*sample(w[:,::-1],wa,t,p)
 def advance(p,v,dt):
  return g.fwd(*p,math.degrees(math.atan2(*v)),dt*math.hypot(*v))[:2]
 p=(float(pt['lon']),float(pt['lat']))
 for sec in range(1200,364*3600,300):
  t=sec/3600
  mid=advance(p,velocity(t,p),150)
  p=advance(p,velocity(t+150/3600,mid),300)
 d=g.inv(*p,float(target['lon']),float(target['lat']))[2]/1000
 print('Midpoint integration',p,d,'km. Difference',1000*abs(d-dist),'m')
 assert abs(d-dist)<.02
print('Direct comparisons at 2 times x 2 latitudes x 2 longitudes x both velocities passed.')
