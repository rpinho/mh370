from index import coords
import shapely as s,pyproj,datetime as dt,json,csv
features=json.load(open("areas.geojson"))['features']
ais=json.load(open("ais.json"))['vessels'][0]
start=dt.datetime(2026,12,6,tzinfo=dt.timezone.utc).timestamp()
end=dt.datetime(2026,12,12,23,tzinfo=dt.timezone.utc).timestamp()
fix=[q for q in ais['fixes'] if start<=q[0]<=end]
assert fix[-1][0]==end
print(len(fix))
rows=[]
for name,(lon,lat) in dict(coords,C=(92.62271,-34.78569),W=(91.24056,-35.69682),SE=(92.435,-35.87045),N1=(92.70611,-34.80409)).items():
 t=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={lon} +lat_0={lat} +datum=WGS84 +units=m',always_xy=True)
 p=s.Point(0,0)
 row={'name':name,'lon':lon,'lat':lat}
 for i,k in [(0,'ATSB'),(1,'gap'),(6,'Site1'),(25,'modeled25'),(26,'all'),(27,'remaining'),(28,'review')]:
  g=s.transform(s.geometry.shape(features[i]['geometry']),t.transform,interleaved=False)
  row[k]=round(p.distance(g.boundary)*.001*(-1 if g.contains(p) else 1),3)
 trips=[]
 for a,b in zip(fix,fix[1:]):
  secs=b[0]-a[0]
  if not 0<secs<=3600:continue
  line=s.LineString([t.transform(q[2],q[1]) for q in [a,b]])
  trips.append([line.distance(p)*.001,dt.datetime.fromtimestamp(a[0],dt.timezone.utc).isoformat(),line.length*3.6/secs])
 for top in [8,50]:
  d,u,v=min(rec for rec in trips if rec[2]<=top)
  row[f'km_{top}']=round(d,3);row[f'utc_{top}']=u;row[f'kmph_{top}']=round(v,3)
 rows.append(row)
with open('later.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
