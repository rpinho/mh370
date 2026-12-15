"""Historic and reconstructed coverage boundaries. Negative values are inside."""
from points import *
import shapely as sh
from shapely.ops import nearest_points
from datetime import datetime
def read(name):
 return json.load(open(root/name))['features']
def project(x,y):
 return pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',always_xy=True)
def main():
 fs=read('north/areas.geojson')
 def shape(f):return sh.geometry.shape(f['geometry']).buffer(0)
 L={k:shape(fs[i]) for k,i in [('old',0),('gaps',1),('south',2),('southOuter',3),('central',4),('site1',6),('recent',25)]}
 L['DeepTow']=shape(read('seabed/dt.geojson')[0])
 for name,keys in [('atsb_coverage',{'publishedOld':{'deeptow','dhj','auv','gophoenix'}}),('oi_coverage',{'oi2018':{'oi2018'},'oi2025':{'oi2025p0','oi2025p1','oi2025p2'}})]:
  features=read('mh370/'+name+'.geojson')
  for k,layers in keys.items():
   L[k]=sh.union_all([shape(a) for a in features if a['properties']['layer'] in layers])
 outlines={k:sh.segmentize(g.boundary,.004) for k,g in L.items()}
 for g in L.values():sh.prepare(g)
 p=sh.Point(0,0);out=[];edges=[]
 for name,x,y in points():
  tr=project(x,y);row=dict(name=name,lon=x,lat=y)
  for k,g in outlines.items():
   edge=sh.transform(g,tr.transform,interleaved=False)
   q=nearest_points(p,edge)[1]
   lon,lat=tr.transform(q.x,q.y,direction='INVERSE')
   d=p.distance(q)/1000*(-1 if sh.contains_xy(L[k],x,y) else 1)
   row[k]=round(d,3)
   edges.append(dict(name=name,layer=k,lon=lon,lat=lat,km=row[k]))
  out.append(row)
 save('masks',out);save('edges',edges)
def tracks():
 rows=[]
 for group in ['sc','phase']:
  trips=[]
  for i in range(1,5 if group=='sc' else 4):
   data=json.JSONDecoder().raw_decode((root/'north'/f'{group}{i}.js').read_text().split('(',1)[1])[0]['data']
   for ship,fix in data.items():
    for a,b in zip(fix,fix[1:]):
     t,v=(datetime.strptime(z[0],'%Y-%m-%d %H:%MZ') for z in (a,b))
     if (v-t).total_seconds()!=3600:continue
     d=geo.inv(a[2],a[1],b[2],b[1])[2]/1000
     if d>50:continue
     trips.append((a,b,d,ship))
  p=sh.Point(0,0)
  for name,x,y in points():
   tr=project(x,y)
   x1,y1=tr.transform(*zip(*[(a[2],a[1]) for a,b,d,ship in trips]))
   x2,y2=tr.transform(*zip(*[(b[2],b[1]) for a,b,d,ship in trips]))
   a=np.stack([x1,y1],axis=1);b=np.stack([x2,y2],axis=1)
   lines=sh.linestrings(np.stack([a,b],axis=1))
   distances=sh.distance(lines,p)/1000
   for cap in (8,50):
    d,j=min((distances[j],j) for j,t in enumerate(trips) if t[2]<cap)
    st,en,speed,ship=trips[j]
    rows.append(dict(name=name,source=group,cap=cap,km=round(d,3),speed=round(speed,3),ship=ship,utc=st[0],lon=st[2],lat=st[1],toLon=en[2],toLat=en[1]))
 save('tracks',rows)
if __name__=='__main__':main();tracks()
