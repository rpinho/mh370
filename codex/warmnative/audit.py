from pathlib import Path
import csv
import numpy as np
from pyproj import Geod
from scipy.sparse.csgraph import connected_components
from controls import controls,examine
controls()
path=Path('../powernative') if Path('../powernative/native.npz').exists() else Path('../../powernative/src')
old=np.load(path/'native.npz')
new=np.load('native.npz')
assert np.array_equal(old['ref'],new['ref'])
assert Path('ranges.txt').read_bytes()==Path('old.txt').read_bytes()==(path/'ranges.txt').read_bytes()
L,T,dx,dy=new['ref']
p=new['pixels'];o=old['pixels']
xy=new['xy'];xy0=old['xy']
assert p.shape==(399,101,101) and o.shape==(105,101,101)
r=list(csv.DictReader(open('mapped.csv')))
x,y=np.array([[float(q['lon']),float(q['lat'])]for q in r]).T
xx=L+(xy[:,0]+.5)*dx;yy=T-(xy[:,1]+.5)*dy
assert np.all(abs(x-xx)<=dx/2) and np.all(abs(y-yy)<=dy/2)
distance=Geod(ellps='WGS84').inv(x,y,xx,yy)[2]
print('maximum center distance m',round(float(max(distance)),5))
print('center, edge, any blank, constant',*examine(p).sum(0),'range',p.min(),p.max())
assert not examine(p).any()
assert np.count_nonzero(p)<np.iinfo(np.int32).max
def union(xy,px):
 d=np.arange(-50,51)
 A=xy[:,0,None,None]+d[None,None,:]
 B=xy[:,1,None,None]+d[None,:,None]
 inds=(B*10000000+A).ravel()
 assert A.max()<10000000
 V=px.ravel()
 order=np.argsort(inds)
 m=inds[order];vv=V[order]
 same=np.diff(m)==0
 assert not np.diff(vv)[same].any()
 keep=np.r_[True,~same]
 return m[keep],vv[keep]
u,v=union(xy,p);u0,v0=union(xy0,o)
hit,ni,oi=np.intersect1d(u,u0,assume_unique=True,return_indices=True)
assert np.array_equal(v[ni],v0[oi])
print('pixels, distinct, duplicated, shared, extra, union',p.size,len(u),p.size-len(u),len(hit),len(u)-len(hit),len(u0)+len(u)-len(hit))
print('shuffled brightness disagreements',int((v[ni]!=np.roll(v0[oi],1)).sum()))
assert (v[ni]!=np.roll(v0[oi],1)).mean()>.5
touch=np.abs(xy[:,None]-xy[None,:]).max(2)<=100
groups,n=connected_components(touch)
print('distinct centers, overlap groups',len(np.unique(xy,axis=0)),groups)
tiles=set()
for ax,ay in xy:
 tiles.update([(int(cx//512),int(cy//512))for cx in [ax-50,ax+50]for cy in [ay-50,ay+50]])
print('tiles',len(tiles))
assert len(tiles)==23
j=((xy-50)//512!=(xy+50)//512)
print('straddling tile x, y, either, both',*j.sum(0),j.any(1).sum(),j.all(1).sum())
for name in ['left','recover','right']:
 sel=np.array([q['mode']==name for q in r]);assert sel.sum()==133
 i,b=union(xy[sel],p[sel])
 print(name,len(i),len(np.intersect1d(i,u0)),connected_components(touch[sel][:,sel])[0],p[sel].min(),p[sel].max())
# independent overlap comparison via rectangular slices
matches=0
for i,k in np.argwhere(np.triu(touch,1)):
 a,b=xy[k]-xy[i]
 def sl(n):return slice(max(n,0),min(101,101+n))
 assert np.array_equal(p[i,sl(b),sl(a)],p[k,sl(-b),sl(-a)])
 matches+=1
print('independent pairwise checks',matches)
assert np.array_equal(np.array([q['display']for q in r]),np.full(399,'1'))
