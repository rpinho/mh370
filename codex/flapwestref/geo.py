from pathlib import Path
import numpy as np,csv
from scipy.spatial import cKDTree
from pyproj import Geod
earth=Geod(ellps='WGS84')
data=Path('../raw')
def xyz(z):
 x,y=np.radians(z.T)
 e=.0066943799901413165;r=6378.137/np.sqrt(1-e*np.sin(y)**2)
 return np.column_stack((r*np.cos(y)*np.cos(x),r*np.cos(y)*np.sin(x),r*(1-e)*np.sin(y)))
def dist(x,y):
 a,b=np.broadcast_arrays(x,y);return earth.inv(*a.T,*b.T)[2]/1000
def coast():
 n=np.load(data/'lengths.npy');z=np.load(data/'pts.npy')
 assert n.sum()==len(z) and n[0]==213065 and np.all(z[0]==z[n[0]-1])
 return z[:n[0]]
def tree(gap=.25):
 z=coast();a,b=z[:-1],z[1:]
 az,_,metres=earth.inv(*a.T,*b.T)
 n=np.maximum(1,np.ceil(metres/(1000*gap)).astype(int))
 i=np.repeat(np.arange(len(n)),n)
 ratio=(np.arange(len(i))-np.repeat(np.cumsum(n)-n,n))/n[i]
 points=np.stack(earth.fwd(*a[i].T,az[i],metres[i]*ratio)[:2],-1)
 return cKDTree(xyz(points)),points,i
T,P,I=tree()
west=coast()
# Conservative threshold recheck at distances nearest 25–75 km by exact geodesic foot search.
def exact(q,tol=.015):
 d,ix=T.query(xyz(q))
 cand=T.query_ball_point(xyz(q),d+tol)
 ns=np.array([len(c)for c in cand])
 k=np.repeat(np.arange(len(ns)),ns)
 j=np.concatenate(cand)
 # account for last interior point on each side of a vertex
 segments=np.unique(np.concatenate([k*len(west)+I[j],k*len(west)+(I[j]-1)%(len(west)-1)]))
 u=segments//len(west);s=segments%len(west)
 a=west[s];b=west[s+1];az,_,length=earth.inv(*a.T,*b.T)
 aq,_,meters=earth.inv(*a.T,*q[u].T)
 # Project in local azimuthal equidistant plane at segment start then refine.
 v=np.clip(meters*np.cos(np.radians(aq-az)),0,length)
 for _ in range(2):
  x,y,back=earth.fwd(*a.T,az,v)
  angle,_,r=earth.inv(x,y,*q[u].T)
  v=np.clip(v-r*np.cos(np.radians(angle-back)),0,length)
 x,y,_=earth.fwd(*a.T,az,v)
 d=np.full(len(q),np.inf)
 np.minimum.at(d,u,earth.inv(x,y,*q[u].T)[2]/1000)
 return d
limits=[25,45,49,49.999,50,50.001,51,55,75]
def classify(q):
 if not len(q):return np.empty(0)
 # nearest vertices on densified segments for all points, only refine distance if a decision could change.
 d=T.query(xyz(q))[0]
 m=np.zeros(len(q),bool)
 for v in limits:m|=abs(d-v)<.004
 if m.any():
  f=exact(q[m]);assert max(abs(f-d[m]))<.003
  d[m]=f
 return d
def save(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
  w.writeheader()
  for row in rows:w.writerow({k:(round(float(v),6)if isinstance(v,(float,np.floating)) else v)for k,v in row.items()})
if __name__=='__main__':
 print(len(P))
 files=sorted(data.glob('*.npz'))
 p=np.load(files[0])['west'][:10000,2:].astype(float);print(np.percentile(classify(p),[0,25,75,100]))
