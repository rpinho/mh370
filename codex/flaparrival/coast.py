from pathlib import Path
import numpy as np, csv, hashlib
from scipy.spatial import cKDTree
from pyproj import Geod
from concurrent.futures import ThreadPoolExecutor
def save(file,cols,rows):
 with open(file+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(cols.split());w.writerows(rows)
def project(p):
 x,y=np.radians(p.astype(float)).T
 return 6371.0088*np.column_stack([np.cos(y)*np.cos(x),np.cos(y)*np.sin(x),np.sin(y)])
def build(pieces):
 dense=[];G=Geod(ellps='WGS84')
 for p in pieces:
  mask=(p[:,0]>=107)&(p[:,0]<=126)&(p[:,1]>=-39)&(p[:,1]<=-15)
  if not mask.any():continue
  assert np.array_equal(p[0],p[-1])
  x=p[:-1][mask[:-1]|mask[1:]];y=p[1:][mask[:-1]|mask[1:]]
  az,_,d=G.inv(*x.T,*y.T)
  dense.extend([x,y])
  for i in np.where(d>750)[0]:
   dense.append(np.array(G.npts(*x[i],*y[i],int(d[i]//750))))
 a=np.unique(np.concatenate(dense),axis=0)
 return cKDTree(project(a)),a
def verify(tree,a):
 rng=np.random.default_rng(55323);q=rng.uniform([110,-36],[122,-18],(8192,2));g=Geod(ellps='WGS84')
 d,i=tree.query(project(q))
 ellip=g.inv(*q.T,*a[i].T)[2]*.001
 assert (abs(d-ellip)[ellip<105]<.006*ellip[ellip<105]+1e-5).all()
 assert tree.query(project(a[:4096]))[0].max()==0
 print(len(a),'points verified',flush=True)
def score(path):
 a=np.load(path);z=a['west'];stop=a['end'];n=2048
 assert np.isfinite(z).all()and np.all(z[:,0]==np.round(z[:,0]))and len(stop)==9*n
 time=z[:,0]*.25;idx=z[:,1].astype(int)
 assert (time<=stop[idx,2]).all()
 # Sample well outside the westernmost island buffered by 100 km.
 x=z[:,2:];good=x[:,0]>=111.5
 q=project(x[good]);distances=[]
 for tree in trees:
  d=np.full(len(time),np.inf);d[good]=tree.query(q,distance_upper_bound=102)[0]
  distances.append(d)
 pair=np.minimum(*distances)
 rows=[]
 for mode,dist in [('main',distances[0]),('both',pair)]:
  for radius in (10,50,100):
   margin=.006*radius+.40
   starts=[]
   for level in (radius-margin,radius,radius+margin):
    arrival=np.full(len(stop),np.inf)
    match=dist<=level;np.minimum.at(arrival,idx[match],time[match])
    starts.append(arrival)
   for day in (90,180,270,300):
    for i,name in enumerate(('A','SE','index12062','ref','south','north','T03','Tetrick','Q')):
     k=slice(n*i,n*(i+1))
     lo,hit,hi=[u[k]<=day for u in starts]
     censored=(stop[k,3]>0)&(stop[k,2]<=day)
     rows.append([path.stem,mode,radius,day,name,n,lo.sum(),hit.sum(),hi.sum(),(censored&~hit).sum(),(censored|hi).sum(),(censored&(stop[k,3]==2)).sum()])
 print(path.name,len(z),flush=True)
 return rows
if __name__=='__main__':
 src=Path('../../flapwest/src')
 pts=np.load(src/'pts.npy');lengths=np.load(src/'lengths.npy')
 assert lengths.sum()==len(pts) and lengths[0]>200000
 parts=np.split(pts,np.cumsum(lengths)[:-1])
 trees=[]
 for group in (parts[:1],parts[1:]):
  tr,a=build(group);verify(tr,a);trees.append(tr)
 paths=sorted(Path('../west').glob('*.npz'));assert len(paths)==12
 save('westinputs','path sha256',[(str(p),hashlib.sha256(p.read_bytes()).hexdigest())for p in paths+[src/'pts.npy',src/'lengths.npy']])
 with ThreadPoolExecutor(4)as pool:
  rows=[r for result in pool.map(score,paths)for r in result]
 save('westcounts','case shore km day site n lower hits upper missed_censored upper_censored dry',rows)
 for r in rows:
  if r[1:4]==['main',50,270] and r[4]=='A':print(r[0],[z[7]for z in rows if z[:4]==r[:4]],flush=True)
