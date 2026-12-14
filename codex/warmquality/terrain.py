from quality import loc,np,csv,Geod,label
from scipy.ndimage import find_objects
from scipy.spatial import cKDTree
from collections import Counter
g=Geod(ellps='WGS84')
d=np.load(loc('darkcontext','context.npz','2b457be64d297044742569dbdb310420493bb2a0952cb6b74dd993924e0d2f76'))
w=np.load(loc('warmnative','native.npz','261563e4d413652a0a24e53d0bb0ec9016e39710923d2b002e9732bee795f60e'))
rows=list(csv.DictReader(open(loc('warmnative','mapped.csv','2914eaec3241102a87bb5b33e533c560225d41d75b244f2cf56b33ca084f2c4c'))))
xy=w['xy'];p=w['pixels'];img=d['pixels']
assert np.array_equal(d['ref'],w['ref'])
L,T,dx,dy=d['ref']
def geo(xy):return np.column_stack((L+dx*(xy[:,0]+.5),T-dy*(xy[:,1]+.5)))
def proximity(points,region):
 # Chunk exact ellipsoidal distances, independent of projected nearest
 b=geo(region)
 result=[]
 for a in np.array_split(points,max(1,len(points)//64)):
  x,y=np.repeat(a,len(b),axis=0).T
  u,v=np.tile(b,(len(a),1)).T
  result.extend(g.inv(x,y,u,v)[2].reshape(len(a),len(b)).min(1))
 return np.asarray(result)
origin=d['xy']-320
blocks,n=label(img<100,np.ones((3,3)))
component=np.bincount(blocks[270:371,270:371].ravel())[1:].argmax()+1
region=np.argwhere(blocks==component)[:,::-1]+origin
assert len(region)==284
R=set(map(tuple,region))
G=geo(region)
print('old 284 terrain region center',G.mean(0).round(6))
point=np.array([[float(r['lon']),float(r['lat'])] for r in rows])
dists=proximity(point,region)
print('old to new contact, nearest row distance m',np.argmin(dists),dists.min().round(2))
# group image patches by actual grid coordinates
common=set();seen=set()
for a,b in zip(xy,p):
 x,y=a-origin
 lx=max(0,x-50);ux=min(641,x+51);ly=max(0,y-50);uy=min(641,y+51)
 if lx>=ux or ly>=uy:continue
 assert np.array_equal(img[ly:uy,lx:ux],b[ly-y+50:uy-y+50,lx-x+50:ux-x+50])
 common.update((v+origin[0],u+origin[1])for u in range(ly,uy)for v in range(lx,ux))
print('shared 641x641 pixels, old component',len(common),len(common&R))
sets=[]
for cap in (80,100,120):
 points=set()
 for a,b in zip(xy,p):points.update(map(tuple,np.argwhere(b<cap)[:,::-1]+a-50))
 counts=[];res=points.copy();groups=[]
 while res:
  start=res.pop();q=[start];cluster={start}
  while q:
   x,y=q.pop()
   for i in range(x-1,x+2):
    for j in range(y-1,y+2):
     if (i,j)in res:res.remove((i,j));q.append((i,j));cluster.add((i,j))
  groups.append(cluster)
 # independent single-link graph via cKDTree
 from scipy.sparse.csgraph import connected_components
 tree=cKDTree(np.array(sorted(points)))
 _,k=connected_components(tree.sparse_distance_matrix(tree,1.42,output_type='coo_matrix'))
 assert sorted(map(len,groups))==sorted(np.bincount(k))
 print('threshold',cap,'pixels',len(points),'old intersection',len(points&R),'largest',sorted(map(len,groups),reverse=True)[:12])
 for group in sorted(groups,key=len,reverse=True):
  if len(group)<20:break
  coords=np.array(sorted(group))
  near=proximity(point,coords)
  print('group',len(group),'centroid',geo(coords).mean(0).round(6),'old overlap',len(group&R),'nearest row and distance m',near.argmin(),near.min().round(1))
 sets.append(points)
data=list(csv.DictReader(open('extra.csv')))
check=list(csv.DictReader(open('checks.csv')))
assert len(data)==len(check)==3591
for j,(r,c) in enumerate(zip(data,check)):
 if float(c['stripe'])<15 and not int(r['smooth5']):continue
 i=j//9
 a=xy[i]+np.array([int(r['off_x']),int(r['off_y'])])
 x,y=a-np.array([12,12])
 box={(u,v) for u in range(x,x+25)for v in range(y,y+25)}
 near=proximity(geo(np.array(sorted(box))),region)
 print(i,rows[i]['mode'],r['off_x'],r['off_y'],'center',geo(a[None])[0].round(6),'stripe, rough, relative',c['stripe'],r['rough'],round(float(r['relative_rough']),3),'old overlap',len(box&R),'dark80,100,120',*[len(box&s)for s in sets],'min old m',near.min().round(1))
from pyproj import Transformer
from scipy.ndimage import map_coordinates
b=np.load(loc('depthcontext','terrain.npz','8a7240d681951ee1ecbd4e36969f768889d97feb690a218e63c4c06c8b353c17'))
X,Y,Z=(b[name]for name in ('X','Y','Z'))
assert np.allclose(np.diff(X),150) and np.allclose(np.diff(Y),-150)
tr=Transformer.from_crs(4326,3857,always_xy=True)
inv=Transformer.from_crs(3857,4326,always_xy=True)
def slope(pts,offset=(0,0),grid=Z):
 x,y=tr.transform(*pts.T)
 east=g.inv(*inv.transform(x-75,y),*inv.transform(x+75,y))[2]
 north=g.inv(*inv.transform(x,y-75),*inv.transform(x,y+75))[2]
 c=(x-X[0])/150+offset[0];r=(Y[0]-y)/150+offset[1]
 def read(u,v):return map_coordinates(grid,[r-v,c+u],order=1,cval=np.nan)
 de=(read(1,0)-read(-1,0))/(2*east)
 dn=(read(0,1)-read(0,-1))/(2*north)
 return np.degrees(np.arctan(np.hypot(de,dn)))
rng=np.random.default_rng(8154)
ex,ny=rng.uniform(-.5,.5,(2,4096))
scale=np.cos(np.deg2rad(G[:,1].mean()))*150
cells=np.arange(-1,2);plane=ex[:,None,None]*cells[None,:]+ny[:,None,None]*cells[::-1,None]
gx=(plane[:,1,2]-plane[:,1,0])/2;gy=(plane[:,0,1]-plane[:,2,1])/2
assert np.allclose(gx,ex) and np.allclose(gy,ny)
assert np.all(abs(np.roll(gx,1)-ex)>1e-8)
for alpha,beta in [(0,0),(.1,.3),(-.6,.5)]:
 verify=slope(G,grid=(alpha*(X-X[0])[None,:]+beta*(Y-Y[0])[:,None])*scale/150)
 assert np.all(abs(verify-np.degrees(np.arctan(np.hypot(alpha,beta))))<.2)
base=slope(np.repeat(G.mean(0)[None],2,axis=0))[0]
print('old slope',round(float(base),3));assert abs(base-24.08)<.04
index=np.array([int(r['row']) for r in data])
at=xy[index]+np.array([[int(r['off_x']),int(r['off_y'])]for r in data])
sel=np.array([int(r['smooth3'])for r in data],bool)
assert sel.sum()==2
print('shared smooth pixels',np.prod(np.maximum(0,25-np.abs(np.diff(at[sel],axis=0)))))
brightness=np.array([float(c['median'])for c in check])
rough=np.array([float(c['madj'])for c in check])
print('bright >=235 total, smooth, adjacent difference min median max',sum(brightness>=235),sum((brightness>=235)&sel),np.quantile(rough[brightness>=235],[0,.5,1]))
allslopes=slope(geo(at))
print('available slopes',np.isfinite(allslopes).sum())
for ix in np.where(sel)[0]:
 here=at[ix]
 shifts=np.array([slope(geo(np.array([here,here])),(i,j))[0]for i in (-1,0,1)for j in (-1,0,1)])
 print('row, slopes, shifted range',index[ix],allslopes[index==index[ix]].round(2),shifts.min().round(2),shifts.max().round(2))
 for seed in (500,8149):
  rng=np.random.default_rng(seed)
  offset=rng.integers(-38,39,(4096,2))
  null=slope(geo(xy[index[ix]]+offset))
  assert np.isfinite(null).all()
  print('local shifts slope >= smooth',seed,int((null>=allslopes[ix]).sum()),'unique',len(set(map(tuple,offset))))
assert np.array_equal(index[sel],[16,214])
print('selected slopes',allslopes[sel].round(3))
