from trajectory import *
from pyproj import Transformer
from shapely.geometry import Polygon
import shapely as sh
ct=list(csv.DictReader(open('points.csv')))
frames=list(csv.DictReader(open('footprints.csv')))
proj=Transformer.from_crs(4326,'+proj=aeqd +lat_0=-34.9 +lon_0=91 +ellps=WGS84',always_xy=True)
def inside(p):
 xy=np.column_stack(proj.transform(*p.T))
 out=np.full((len(p),4),np.nan)
 for j,row in enumerate(frames):
  poly=Polygon([proj.transform(float(row[k+'_lon']),float(row[k+'_lat'])) for k in ('NW','NE','SE','SW')])
  pts=sh.points(xy)
  out[:,j]=sh.distance(pts,poly.boundary)*np.where(sh.contains(poly,pts),1,-1)/1000.
 return out
def cluster():
 focus=np.array([float(ct[0]['lon']),float(ct[0]['lat'])]);assert ct[0]['name']=='FD0078'
 hit=run(focus[None,:],np.array([.012]))[0]
 d=dist(hit,coords);ix=np.argmin(d)
 print('target',hit,'match',obs[ix]['id'],d[ix],'frame',inside(hit[None,:]))
 rng=np.random.default_rng(20260308)
 n=4096
 samples=np.column_stack(G.fwd(np.full(n,focus[0]),np.full(n,focus[1]),rng.uniform(-180,180,n),25000*np.sqrt(rng.random(n)))[:2])
 q=run(samples,np.full(n,.012))
 np.savez_compressed('disk.npz',samples=samples,end=q)
 with open('controls.csv','w') as f:
  wr=csv.writer(f);wr.writerow('starts windage N in_smaller_image in_image in_expanded_image near_target near_any_best near_any_object near_any_best_5km within10km_best'.split())
  def tally(label,w,b):
   edge=inside(b).max(axis=1)
   near=dist(b[:,None,:],coords[None,:,:])
   wr.writerow([label,w,len(b),*[np.sum(edge>=k) for k in (.5,0,-.5)],np.sum(near[:,ix]<=d[ix]),np.sum(near[:,level==5].min(axis=1)<=d[ix]),np.sum(near.min(axis=1)<=d[ix]),np.sum(near[:,level==5].min(axis=1)<=5),np.sum(near[:,level==5].min(axis=1)<=10)])
  tally('disk',.012,q)
  g=np.loadtxt('grid.csv',skiprows=1,delimiter=',')
  for w in [0,.012,.03]:tally('arc',w,g[g[:,4]==w,5:7])
 with open('framed.csv','w') as f:
  wr=csv.writer(f);wr.writerow('name windage lon lat edge1_km edge2_km edge3_km edge4_km closest closest_km'.split())
  ln=list(sites)+[a['name'] for a in ct]
  p=np.array([*sites.values(),*[(float(a['lon']),float(a['lat'])) for a in ct]])
  w=np.tile([0.,.012,.03],len(p))
  x=run(np.repeat(p,3,axis=0),w)
  for s,u,r,t in zip(np.repeat(ln,3),w,x,inside(x)):
   ds=dist(r,coords);k=np.argmin(ds)
   wr.writerow([s,u,*r.round(6),*t.round(4),obs[k]['id'],round(ds[k],5)])
if __name__=='__main__':cluster()
