from geo import *
from pyproj import Transformer
from shapely import LineString,points,distance,STRtree,linestrings
project=Transformer.from_crs('EPSG:4326','EPSG:32750',always_xy=True)
def xy(z):return np.column_stack(project.transform(*z.T))*.001
# Independent UTM 50S, broken into 96-edge pieces, no staged prefilter or original ECEF index.
v=xy(coast())
lines=[LineString(v[i:i+97]) for i in range(0,len(v)-1,96)]
index=STRtree(lines)
def check(path):
 saved=np.load('../scratch/'+path.name)['a']
 w=np.load(path)['west'].astype(float)
 q=w[w[:,0]<=1080]
 # cells 0.15° on each side, maximum center-to-cell corner distance <12 km
 p=q[:,2:];key=(np.round((p-[110,-36])/.15)).astype(int)
 packed=key[:,0]*140+key[:,1]
 cells,inv=np.unique(packed,return_inverse=True)
 centers=np.column_stack([cells//140,cells%140])*.15+[110,-36]
 ix,distances=index.query_nearest(points(xy(centers)),return_distance=True,all_matches=False)
 approximate=np.zeros(len(cells));approximate[ix[0]]=distances
 a=approximate[inv]
 # UTM metric known to ~0.4% at box extremities; allow 1%. Lower <37.5, upper >62.5.
 m=np.flatnonzero((a>37.5)&(a<62.5))
 rows=np.array(q[:,1],int)
 accepted=np.zeros(len(saved),bool)
 accepted[rows[a<=37.5]]=True
 m=m[~accepted[rows[m]]]
 ix,d=index.query_nearest(points(xy(p[m])),return_distance=True,all_matches=False)
 utm=np.full(len(m),np.inf);utm[ix[0]]=d
 accepted[rows[m[utm<=49.5]]]=True
 raw_utm=accepted.copy();raw_utm[rows[m[utm<=50]]]=True
 near=m[(utm>49.5)&(utm<=50.5)&~accepted[rows[m]]]
 # independent exhaustive geodesic point-to-segment optimization over candidate lines, bracket by UTM.
 for j in near:
  if accepted[rows[j]]:continue
  point=xy(p[[j]])[0];cand=index.query(points(point),predicate='dwithin',distance=50.55)
  ids=np.unique(np.concatenate([np.arange(i*96,min(i*96+96,len(v)-1))for i in cand]))
  x=v[ids];delta=v[ids+1]-x
  s=np.clip(np.sum((point-x)*delta,1)/np.maximum(1e-14,np.sum(delta**2,1)),0,1)
  use=ids[np.linalg.norm(point-(x+s[:,None]*delta),axis=1)<50.55]
  a=west[use];b=west[use+1]
  az,_,length=earth.inv(*a.T,*b.T)
  lo=np.zeros(len(a));hi=length.copy()
  def evaluate(along):return dist(np.stack(earth.fwd(*a.T,az,along)[:2],axis=-1),p[j])
  for k in range(16):
   aa=(lo*2+hi)/3;bb=(lo+hi*2)/3
   better=evaluate(aa)<evaluate(bb)
   lo=np.where(better,lo,aa);hi=np.where(better,bb,hi)
  best=min(evaluate(lo).min(),evaluate(hi).min(),dist(a,p[j]).min(),dist(b,p[j]).min())
  if best<=50:accepted[rows[j]]=True
 assert np.array_equal(accepted,saved<=50),path
 print(path.stem,len(near),np.count_nonzero(raw_utm!=accepted),flush=True)
 return dict(file=path.stem,positions=len(p),near=len(near),utm_disagreements=np.count_nonzero(raw_utm!=accepted),refined_disagreements=np.count_nonzero(accepted!=(saved<=50)))
if __name__=='__main__':
 import concurrent.futures as cf
 with cf.ProcessPoolExecutor(2) as pool:save('referee',list(pool.map(check,sorted(data.glob('*.npz')))))
