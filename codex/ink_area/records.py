from area import *
import json
from pyproj import Transformer
def make(lon,lat):
 az=np.arange(0,-360,-3.)
 x,y,back=g.fwd(np.full(az.shape,float(lon)),np.full(az.shape,float(lat)),az,np.full(az.shape,1000.))
 return np.vstack((np.c_[x,y],[x[0],y[0]]))
def verify(lon,lat,xy):
 tr=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={lon} +lat_0={lat} +datum=WGS84',always_xy=True)
 x,y=tr.transform(*xy.T)
 assert np.array_equal(xy[0],xy[-1])
 assert abs(np.hypot(x,y)-1000).max()<.001
 assert np.all(x[1:]*y[:-1]<x[:-1]*y[1:])
 assert abs(g.polygon_area_perimeter(*xy.T)[0]*1.e-6-np.pi)<.002
def main():
 rng=np.random.default_rng(928);n=4096
 lon=rng.uniform(88,95,n);lat=rng.uniform(-40,-30,n)
 x,y,_=g.fwd(lon,lat,rng.uniform(0,360,n),np.full(n,1000.))
 assert np.max(abs(g.inv(lon,lat,x,y)[-1]-1000))<.001
 assert np.sum(abs(g.inv(lon,lat,x,rng.permutation(y))[-1]-1000)<.001)<6
 out=dict(type='FeatureCollection',features=[])
 sample=[dict(site=r['id'],lon=r['lon'],lat=r['lat'])for r in csv.DictReader(open('samples.csv'))if r['old_keep']=='1']
 assert len(sample)==17
 refs=[r for r in csv.DictReader(open('sites.csv')) if r['site'] in ['A','B','C','FE0194','FE0196']]
 assert len(refs)==5 and all(r['site']!='12062' for r in refs)
 assert sum(r['site']=='12062' for r in sample)==1
 for r in refs+sample:
  k=r['site']
  x,y=float(r['lon']),float(r['lat'])
  xy=make(x,y)
  verify(x,y,xy)
  out['features'].append(dict(type='Feature',properties=dict(id=k,lon=x,lat=y,radius_m=1000,kind='catalogue control'if k.startswith('FE')else 'record lookup',use='Archive matching only'),geometry=dict(type='Polygon',coordinates=[xy.tolist()])))
 assert len(set(f['properties']['id'] for f in out['features']))==len(out['features'])==22
 with open('record-zones.geojson','w')as f:json.dump(out,f,indent=1)
 for r in json.load(open('record-zones.geojson'))['features']:
  p=r['properties']
  verify(p['lon'],p['lat'],np.array(r['geometry']['coordinates'][0]))
if __name__=='__main__':main()
