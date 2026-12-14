from pathlib import Path
import gzip,json,csv,collections
from datetime import datetime
import numpy as np,shapely as s
from pyproj import Geod,Transformer
g=Geod(ellps='WGS84')
def load(name):return json.load(gzip.open(name+'.json.gz'))
def vectors(a,b):
 v=b-a
 t=np.clip(-np.sum(a*v,axis=1)/np.maximum(1e-16,np.sum(v*v,axis=1)),0,1)
 return np.linalg.norm(a+t[:,None]*v,axis=1)
def tests():
 rng=np.random.default_rng(820)
 a=rng.uniform(-500,500,(4096,2));b=rng.uniform(-500,500,(4096,2))
 assert np.allclose(vectors(a,b),s.distance(s.linestrings(np.stack((a,b),axis=1)),s.Point(0,0)))
 p=rng.uniform(-.4,.4,(4096,2));d=rng.uniform(.01,.05,4096)
 q=s.box(p[:,0]-d,p[:,1]-d,p[:,0]+d,p[:,1]+d)
 assert s.covers(q,s.points(p)).all() and not s.covers(q,s.points(p+.3)).any()
 assert not s.covers(q,s.points(p+d[:,None]*1.1)).any()
 assert (s.distance(q,s.points(p+d[:,None]*1.1))>0).all()
 assert np.allclose(vectors(a,-a),0) and np.all(vectors(a+1000,b+1000)>0)
 print('4096 planted boxes, shifted nulls, crossing and oblique segments')
tests()
q=list(csv.DictReader(open('modeled.csv')))
m=list(csv.DictReader(open('mapped.csv')))
for i in sorted(set(int(a['control'])for a in q)):
 q.append(dict(row=i,lon=m[i]['lon'],lat=m[i]['lat'],blank_1km='control'))
ll=np.array([[float(a['lon']),float(a['lat'])]for a in q])
assert len(q)==59 and np.all((ll>[87.88,-38.62])&(ll<[89.82,-37.03]))
reg=load('register')
assert len(reg['features'])==reg['numberMatched']==reg['numberReturned']==14
assert not load('ncei')['features']
trackline=load('trackline')
assert not trackline.get('exceededTransferLimit') and len(trackline['features'])==7
clip=s.box(87.8,-38.7,89.9,-36.95)
polys={}
for name in ('register','depth','back'):
 for i,rec in enumerate(load(name)['features']):
  key=f'ga{rec["properties"]["GAID"] or ("unknown"+str(i))}' if name=='register' else name
  geom=s.geometry.shape(rec['geometry'])
  if not geom.is_valid:
   a=geom.buffer(0);b=s.make_valid(geom)
   assert np.array_equal(s.covers(a,s.points(ll)),s.covers(b,s.points(ll)))
   geom=a;print('repaired',key)
  part=geom.intersection(clip)
  assert np.array_equal(s.covers(geom,s.points(ll)),s.covers(part,s.points(ll)))
  polys[key]=s.segmentize(part,.002)
lines=[]
for a in trackline['features']:
 for p in a['geometry']['paths']:
  if len(p)>1:lines.append((a['attributes']['SURVEY_ID'],s.segmentize(s.LineString(p).intersection(clip),.002)))
data=[]
for key,d in load('tracks').items():
 for vessel,items in d.items():
  for a,b in zip(items,items[1:]):
   t,u=[datetime.strptime(k[0],'%Y-%m-%d %H:%MZ')for k in [a,b]]
   if (u-t).total_seconds()!=3600:continue
   ll1,ll2=a[2:0:-1],b[2:0:-1]
   d=g.inv(*ll1,*ll2)[2]
   if d>50000:continue
   data.append((key,vessel,a[0],d,*ll1,*ll2))
arr=np.array([k[3:]for k in data])
tab=[]
for pt,row in zip(ll,q):
 tr=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={pt[0]} +lat_0={pt[1]} +datum=WGS84 +units=m',always_xy=True)
 def project(poly):return s.transform(poly,tr.transform,interleaved=False)
 zero=s.Point(0,0)
 out=dict(row=row['row'],sample=row['blank_1km'],lon=pt[0],lat=pt[1])
 for key,poly in polys.items():
  mapped=project(poly)
  inside=poly.covers(s.Point(*pt))
  assert inside==mapped.covers(zero)
  dist=mapped.boundary.distance(zero)
  out[key]=round(float(dist)*(-1 if inside else 1),1)
 old=min((project(p).distance(zero),k)for k,p in lines if not p.is_empty)
 out['noaa_name']=old[1];out['noaa_m']=round(old[0],1)
 a=np.array(tr.transform(arr[:,1],arr[:,2])).T;b=np.array(tr.transform(arr[:,3],arr[:,4])).T
 d=vectors(a,b)
 assert np.allclose(d,s.distance(s.linestrings(np.stack((a,b),axis=1)),zero))
 for key in ['sc','phase']:
  for limit in [50,8]:
   allowed=np.array([i for i,v in enumerate(data)if v[0].startswith(key) and v[3]<limit*1000])
   k=allowed[d[allowed].argmin()]
   tag=key+str(limit)
   out[tag+'_m']=round(float(d[k]),1);out[tag+'_track']=data[k][0];out[tag+'_time']=data[k][2];out[tag+'_kmh']=round(data[k][3]/1000,2)
 tab.append(out)
with open('survey.csv','w')as f:
 w=csv.DictWriter(f,list(tab[0]));w.writeheader();w.writerows(tab)
for name in ('1','0','control'):
 a=[z for z in tab if z['sample']==name]
 print('sample',name,'n',len(a))
 for key in [*polys,'noaa_m','sc50_m','sc8_m','phase50_m','phase8_m']:
  v=np.array([z[key]for z in a])
  print(key,'min',v.min(),'inside/1km/5km',*(sum(v<=x)for x in [0,1000,5000]))
for z in tab:
 if int(z['row'])in [207,386,417]:print(z)
