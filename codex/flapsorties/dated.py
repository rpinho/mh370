from maps import *
import datetime,re
from shapely.ops import transform
from pyproj import Transformer
# Table reference, search area km2, nominal spacing NM, aircraft, vessels, PDF page
tables=[
(10,32,[(65938,'40',1,2),(320855,'40',4,1)]),
(12,33,[(67827,'40/9',5,1),(22869,'2',6,1),(40178,'3',7,3),(59138,'3/4',9,1),(72501,'3/4/5',10,1),(0,'N/A',1,0),(74420,'2/3/4',11,5),(0,'2/5',9,5)]),
(14,37,[(298636,'14',10,6),(274705,'15',8,6),(251009,'12',10,8),(164087,'16',10,9),(223143,'12',11,9),(236966,'15',9,9),(283329,'15/10/4',9,9)]),
(16,40,[(253299,'20/15/8',13,9),(196898,'14/9',9,9),(216309,'15/10',10,11),(189655,'15/10',12,11)]),
(17,41,[(77333,'4',11,13),(75424,'4',12,14),(57923,'4',11,13),(42977,'4/3',12,12),(41393,'4',7,13),(57466,'5',9,13),(47706,'5',9,11),(49715,'5',9,11),(33199,'5',14,11),(41579,'5',12,12)]),
(18,42,[(35078,'5',9,13),(48190,'7/5',8,12),(41229,'5',8,11),(49492,'4',8,11),(31627,'4',4,11),(32680,'4',5,10),(51923,'4',8,11),(49241,'4',6,11),(56206,'4',7,11),(0,'N/A',0,11),(42839,'4',6,11)])]
def daily():
 out=[]
 for table,page,records in tables:
  text=re.sub(r'\s','',op[page-1].get_text())
  assert ('Table%d:'%table)in text
  for a,s,n,v in records:
   day=datetime.date(2014,3,18)+datetime.timedelta(days=len(out))
   name=day.strftime('%d-%b-%y').lstrip('0')
   assert name in text
   tail=text.split(name)[-1]
   if a:assert ('{:,}'.format(a)+s+str(n)+str(v)) in tail[:130],(name,tail[:130])
   else:assert s+str(n)+str(v) in tail[:130]
   label='unlocated'
   if len(out)<2:label='reported_daily'
   elif len(out)<10:label='south_of_region'
   elif len(out)<16:label='interval_union_only'
   if not a:label='weather_no_air' if day.month==3 else 'zero_reported'
   out.append(dict(date=day.isoformat(),page=page,table=table,area_km2=a,spacing_NM=s,aircraft=n,vessels=v,spatial=label))
 assert len(out)==42 and out[-1]['date']=='2014-04-28'
 assert op[32].get_text().count('No aviation search due to weather')==2
 save('daily',out)
def interval(th):
 # Extract grey cumulative area within northern subset of Figure 17. Prior 18-27 March regions disconnected south of y=340, west of x=300.
 r,g,b=img(98).transpose(2,0,1)
 Y,X=np.mgrid[297:360,296:424]
 m=(r[Y,X]>th)&(r[Y,X]+70>b[Y,X])&(r[Y,X]<212)
 m&=~((Y>=340)&(X<325))
 poly=[]
 for x,y in zip(X[m],Y[m]):
  v=xy(98,[x-.5,y+.5]);u=xy(98,[x+.5,y-.5])
  poly.append(box(*v,*u))
 geom=sh.union_all(poly).intersection(box(85,-41,100,-32))
 return sh.union_all([p for p in sh.get_parts(geom) if p.area>.02])
def output():
 feats=json.loads(Path('reported.geojson').read_text())['features'][:2]
 geom=interval(90)
 area=abs(earth.geometry_area_perimeter(sh.orient_polygons(geom))[0])/1e6
 attrs=dict(start='2014-03-28',end='2014-04-02',figure=17,source='AMSA via ATSB',kind='partial_cumulative_clipped_32S_north_limit',track=False,POD=None,area_km2=area,table_km2=None,margin_km=35)
 feats.append(dict(type='Feature',properties=attrs,geometry=mapping(sh.orient_polygons(geom))))
 tests=[]
 for th in [85,90,95]:
  z=interval(th)
  tests.append(dict(threshold=th,area=abs(earth.geometry_area_perimeter(sh.orient_polygons(z))[0])/1e6,IoU=z.intersection(geom).area/z.union(geom).area,tip_overlapped=z.intersection(Polygon(xy(98,shapes[98]))).area/Polygon(xy(98,shapes[98])).area))
 save('interval',tests)
 proj=Transformer.from_crs('EPSG:4326','+proj=aeqd +lat_0=-37 +lon_0=92 +datum=WGS84 +units=m',always_xy=True)
 Y,X=np.mgrid[0:180,0:300];lon=85+(X+.5)/20;lat=-32-(Y+.5)/20
 x,y=proj.transform(lon,lat)
 output_rows=[];labels={}
 for feature in feats:
  job=feature['properties'];job['margin_km']=35
  q=sh.geometry.shape(feature['geometry'])
  assert q.is_valid and job['track']is False and job['POD']is None
  projected=sh.transform(q.segmentize(.02),proj.transform,interleaved=False)
  for bw in [-100,-35,0,35,100]:
   vv=projected.buffer(bw*1000)
   mask=sh.intersects_xy(vv,x,y)
   if bw==0:
    check=sh.intersects_xy(q,lon,lat)
    assert np.sum(mask!=check)<5
   labels['fig%d_%+d'%(job['figure'],bw)]=mask.astype('u1')
   output_rows.append(dict(start=job['start'],end=job['end'],buffer_km=bw,cells=mask.sum()))
  assert job['start']<='2014-04-02' and job['end']<='2014-04-02'
 save('sensitivity',output_rows)
 np.savez_compressed('footprints.npz',lon=lon[0],lat=lat[:,0],**labels)
 Path('intervals.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=feats),indent=2)+'\n')
if __name__=='__main__':daily();output()
