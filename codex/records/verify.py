from test import *
import hashlib
from pathlib import Path
# Known 5% E, 12% N plane, and an independent Sobel implementation.
y,x=np.mgrid[0:41,0:41]
for k in (1,4):
 p=slope(.05*123*x-.12*122*y,123,122,k)
 assert np.allclose(p[k:-k,k:-k],np.rad2deg(np.arctan(.13)))
for k in ('A','W','SE'):
 lo,la,z,dx,dy,sl,*rest=load(k)
 u=nd.sobel(z,axis=1)/(8*dx)
 v=nd.sobel(z,axis=0)/(8*dy)
 d=np.rad2deg(np.arctan(np.hypot(u,v)))
 assert np.nanmax(abs(d-sl))<1e-8
print('Correct gradients on a 13% test plane and all finite Sobel cross-checks')
f=np.load('fine_A.npz')
X,Y=np.meshgrid(f['axis'],f['axis'])
R=np.hypot(X,Y)
for m,name in [(f['pix'][3],'GoPhoenix image'),(f['ms'][2],'GoPhoenix WFS')]:
 print(name,'nearest m',round(float(R[m].min()),1),'count within 10 km',int(np.sum(m&(R<10000))))
assert R[f['pix'][3]].min()>17000 and R[f['ms'][2]].min()<=2100
for r in csv.DictReader(open('connectivity.csv')):
 assert (r['open_edges']=='') == (r['site'] in ('A','B') and r['layer']=='all')
 if r['site']=='A' and r['layer']=='dt':assert 1750<int(r['clearance_m'])<1900
for r in csv.DictReader(open('terrain.csv')):
 if r['radius_m']=='1000':
  assert r['n']==r['n_depth']==r['n_slope']
  if r['site'] in ('A','B'):assert float(r['maximum'])<10
  if r['site']=='SE':assert float(r['p95'])>25
print('Complete one-kilometre samples and connectivity checks passed')
