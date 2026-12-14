from pathlib import Path
import sys,os,csv,json,numpy as np,shapely as s
from pyproj import Geod
from scipy.optimize import brentq
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'ulich36'))
from contextlib import chdir
with chdir(root/"ulich36"):import test as arc
assert Path(arc.__file__).parent==root/'ulich36'
g=Geod(ellps='WGS84')
def sample(z,meta,x,y):
 left,top,dx,dy,n,m=meta
 c=np.floor((x-left)/dx).astype(int);r=np.floor((top-y)/dy).astype(int)
 inside=(c>=0)&(r>=0)&(c<n)&(r<m)
 mask=np.zeros(x.shape,bool)
 mask[inside]=((z[r[inside],c[inside]//8]>>(7-c[inside]%8))&1)>0
 return mask
def lab():
 n=4096;rng=np.random.default_rng(3755)
 x=rng.uniform(-1,1,n);y=rng.uniform(-1,1,n);p=s.box(-.7,-.6,.8,.7)
 a=(x>-.7)&(x<.8)&(y>-.6)&(y<.7)
 assert np.array_equal(a,s.contains_xy(p,x,y))
 assert (a!=s.contains_xy(p,x[rng.permutation(n)],y)).sum()>500
 bits=rng.integers(0,2,(100,121),dtype='u1')
 c=rng.integers(0,121,n);r=rng.integers(0,100,n)
 z=np.packbits(bits,axis=1);ref=(87.,-35.,.001,.001,121,100)
 x=87.+(c+.5)*.001;y=-35.-(r+.5)*.001
 assert np.array_equal(bits[r,c],sample(z,ref,x,y))
 assert sum(sample(z,ref,x,y)!=sample(z,ref,x[rng.permutation(n)],y))>1800
 assert not sample(z,ref,x+1,y).any()
 d=rng.uniform(50.,50000.,n);theta=rng.uniform(-180,180,n)
 u,v,_=g.fwd(x,y,theta,d)
 assert max(abs(g.inv(x,y,u,v)[2]-d))<.00001
 print('4096 controls passed')
def load():
 a=np.load('display.npz');pix=[(a['mask'+str(i)],a['ref'+str(i)])for i in range(4)]
 vectors={}
 for name in ['dt','dh','ph']:
  geom=json.load(open(root/'seabed'/(name+'.geojson')))['features'][0]['geometry']
  q=s.geometry.shape(geom);vectors[name]=q if q.is_valid else q.buffer(0)
 for name in ['oi_coverage','atsb_coverage']:
  for row in json.load(open(root/'mh370'/(name+'.geojson')))['features']:
   k=row['properties']['layer']
   if k in ['oi2018','oi2025p0','oi2025p1','oi2025p2','auv','deeptow','dhj','gophoenix']:vectors[k]=s.geometry.shape(row['geometry']).buffer(0)
 for p in vectors.values():s.prepare(p)
 def scan(x,y):
  values=[sample(z,m,x,y)for z,m in pix];allp=np.any(values,axis=0)
  vec={k:s.contains_xy(p,x,y)for k,p in vectors.items()}
  return dict(display=allp,auv=values[0],dt=values[1],dhj=values[2],ph=values[3],dt_vector=vec['dt'],other_bounds=vec['dh']|vec['ph'],atsb=np.any([vec[k]for k in ['deeptow','auv','dhj','gophoenix']],axis=0),oi18=vec['oi2018'],oi25=np.any([vec[k]for k in ['oi2025p0','oi2025p1','oi2025p2']],axis=0))
 return scan
def seed():
 rows=[]
 for tag,values in [('core',range(3755,3781)),('control',range(3600,3901,5))]:
  for i in values:
   y=-i/100.
   for h in (11582.4,6000.,2000.,0.):
    arc.h=h
    for offset in (0,-63,63):
     x=brentq(lambda u:arc.tof(arc.t1,u,y)-18400-offset,72.,105.)
     rows.append((tag,x,y,h,offset))
 return rows
def run():
 lab();scan=load();base=seed()
 records=[r for r in csv.DictReader(open(root/'contacts/catalog.csv'))if r['source']=='catalog']
 assert len(records)==43
 a=np.array([[float(i['lon']),float(i['lat'])]for i in records])
 positions=[];groups=[]
 for dist in (0,5,10,20,30,50):
  for az in ([0]if dist==0 else [*range(0,360,45),186]):
   for tag,x,y,h,off in base:
    u,v,_=g.fwd(x,y,az,dist*1000)
    positions.append((u,v));groups.append((tag,y,h,off,dist,az))
 x,y=np.asarray(positions).T
 seen=scan(x,y)
 # A separate mesh of local 1 km circles, 50 m grid and azimuthal equidistant coordinates.
 rows=[];summary={};missing=[]
 for j,(tag,lat,h,off,dist,az) in enumerate(groups):
  if tag=='core' and not seen['display'][j]:
   missing.append(dict(lat=lat,h=h,offset=off,km=dist,bearing=az,lon_end=x[j],lat_end=y[j]))
  if dist and az!=186:az='eight'
  key=tag,h,off,dist,az
  if key not in summary:summary[key]=dict(window=tag,h=h,offset=off,km=dist,bearing=az,n=0,**{k:0 for k in seen})
  r=summary[key];r['n']+=1
  for k,v in seen.items():r[k]+=int(v[j])
  if dist or off or h!=11582.4:continue
  def circle(step):
   t=np.arange(-1000,1000+1,step);m,n=np.meshgrid(t,t);b=np.hypot(m,n);w=b<=1000
   u,v,_=g.fwd(np.full(w.sum(),x[j]),np.full(w.sum(),y[j]),np.degrees(np.arctan2(m[w],n[w])),b[w])
   return scan(u,v)['display'].mean()
  d=g.inv(np.full(len(a),x[j]),np.full(len(a),y[j]),a[:,0],a[:,1])[2]
  m=d.argmin();obj=records[m]
  rows.append(dict(window=tag,lat=y[j],lon=x[j],**{k:int(v[j])for k,v in seen.items()},disc50=circle(50),disc25=circle(25),nearest=obj['id'],block=obj['block'],catalog_km=d[m]/1000.))
 arc.out('missing',missing);arc.out('centres',rows);arc.out('summary',list(summary.values()))
 for r in summary.values():
  if r['offset']==0 and not r['km']:print(r)
 for tag in ['core','control']:
  q=[i for i in rows if i['window']==tag]
  print(tag,min(i['disc25'] for i in q),min(i['catalog_km']for i in q),max(abs(i['disc25']-i['disc50'])for i in q))
if __name__=='__main__':run()
