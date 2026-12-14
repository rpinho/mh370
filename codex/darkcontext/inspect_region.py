from pathlib import Path
import numpy as np
from scipy.ndimage import label
from pyproj import Geod
from scipy.spatial import ConvexHull
from scipy.spatial.distance import cdist
def groups(img,cap=100):
 return label(img<cap,np.ones((3,3),int))
rng=np.random.default_rng(372)
for _ in range(4096):
 x,y,w,h=rng.integers(1,11,4)
 t=np.full((22,22),200,dtype='u1');t[y:y+h,x:x+w]=rng.integers(20,100)
 k,n=groups(t);assert n==1 and k.sum()==w*h
 k,n=groups(250-t//2);assert n==0
a=np.load('context.npz');px=a['pixels'];x,y=a['xy'];L,T,dx,dy=a['ref']
assert px.shape==(641,641)
g=Geod(ellps='WGS84')
X=L+(x+.5)*dx;Y=T-(y+.5)*dy
native=Path('../powernative')
if not (native/'native.npz').exists():native=Path('../../powernative/src')
orig=np.load(native/'native.npz')
assert np.array_equal(px[270:371,270:371],orig['pixels'][10])
import csv
r=list(csv.DictReader(open(native/'mapped.csv')))[10]
def describe(i,j):
 a=L+(x+.5+j-320)*dx;b=T-(y+.5+i-320)*dy
 az,_,d=g.inv(a*0+float(r['lon']),b*0+float(r['lat']),a,b)
 coords=np.stack([np.sin(np.deg2rad(az))*d,np.cos(np.deg2rad(az))*d],axis=1)
 hull=coords[ConvexHull(coords).vertices]
 w,U=np.linalg.eigh(np.cov(coords.T))
 print('bbox',j.min(),j.max(),i.min(),i.max(),'closest',round(float(min(d)),2),'diameter',round(float(cdist(hull,hull).max()),2),'axis',round(float(np.rad2deg(np.arctan2(*U[:,1]))%180),2),'axis ratio',round(float(np.sqrt(w[1]/w[0])),2),'touch seams',np.any(j==453),np.any(i==256))
for cap in [80,100,120,150]:
 k,n=groups(px,cap);q=k[270:371,270:371];ix=np.bincount(q.ravel(),minlength=n+1)[1:];sizes=np.bincount(k.ravel())[1:]
 print(cap,'count',n,'>=20',np.sum(sizes>=20),'largest sizes',sorted(map(int,sizes),reverse=True)[:7])
 for idx in np.where(ix>=20)[0]:
  i,j=np.where(k==idx+1)
  print('observed',ix[idx],len(i),'larger',np.sum(sizes>len(i)))
  describe(i,j)
