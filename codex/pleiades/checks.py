"""Derived scale sensitivity only. Equal total weight per connected set of selected returns."""
import csv,numpy as np,pyproj,shapely as sh,json
from scipy.sparse.csgraph import connected_components
from frames import G,save
obj=list(csv.DictReader(open('objects.csv')))
pts=np.array([[float(r['lon']),float(r['lat'])] for r in obj])
grade=np.array([int(r['origin']) for r in obj])
scene=np.array([int(r['scene']) for r in obj])
assert np.bincount(grade)[1:].tolist()==[2,12,17,27,12]
assert [r['id'] for r in obj if r['french_flag']=='True']==['PHR2_11','PHR2_12']
i,j=np.indices((len(obj),len(obj)))
dist=G.inv(*pts[i].reshape(-1,2).T,*pts[j].reshape(-1,2).T)[2].reshape(i.shape)
d=np.flatnonzero(np.isin([r['id'] for r in obj],['PHR4_02','PHR4_03','PHR4_04','PHR4_05']))
for idx in [d,d[1:]]:
 print('Diameter in meters',idx,dist[np.ix_(idx,idx)].max())
allweights=[]
for n in [1,4,5]:
 idx=np.flatnonzero(grade>=n); w=dist[np.ix_(idx,idx)]
 for radius in [250,500,1000,2000]:
  count,g=connected_components(w<=radius,directed=False)
  assert all(np.ptp(scene[idx[g==a]])==0 for a in range(count))
  freq=np.bincount(g)
  sizes=[len(set(g[scene[idx]==s])) for s in range(1,5)]
  print('min grade',n,'threshold m',radius,'components',count,sizes)
  for k,v in enumerate(idx):
   allweights.append(dict(id=obj[v]['id'],min_grade=n,threshold_m=radius,component=int(g[k])+1,component_size=freq[g[k]],weight=round(1/(count*freq[g[k]]),10)))
save('blocks.csv',allweights)
features=json.load(open('footprints.geojson'))['features']
scales=[]
for k,f in enumerate(features,1):
 p=sh.geometry.shape(f['geometry']);o=p.centroid
 t=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lat_0={o.y} +lon_0={o.x} +datum=WGS84 +units=m',always_xy=True)
 q=sh.transform(p,t.transform,interleaved=False)
 xy=np.array(t.transform(*pts[scene==k].T)).T;obs=sh.points(xy)
 assert sh.covers(q,obs).all()
 v=np.asarray(q.exterior.coords)
 edges=np.linalg.norm(v[1:]-v[:-1],axis=1)
 loss=[r['id'] for r,a in zip([r for r in obj if int(r['scene'])==k],sh.distance(q.boundary,obs)) if a<500]
 scales.append(dict(scene=k,lon=round(o.x,6),lat=round(o.y,6),N_km=round(edges[0]/1000,2),E_km=round(edges[1]/1000,2),S_km=round(edges[2]/1000,2),W_km=round(edges[3]/1000,2),exposure_area_km2=round(q.area/1e6,2),buffer500_km2=round(q.buffer(500).area/1e6,2),near_edge_500m=' '.join(loss)))
print(scales)
save('extent_checks.csv',scales)
