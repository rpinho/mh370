import json,pyproj,shapely as sh
from extract import sites
from test import table
data=json.load(open('ncei_track.json'))
rows=[]
for f in data['features']:
 for key,(x,y) in sites.items():
  tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True)
  segments=[sh.LineString([tr.transform(*p) for p in l]) for l in f['geometry']['paths']]
  d,j=min((seg.distance(sh.Point(0,0)),j) for j,seg in enumerate(segments))
  rows.append(dict(site=key,survey=f['attributes']['SURVEY_ID'],km=round(d/1000,3),segment=j,segment_km=round(segments[j].length/1000,3)))
table('tn364.csv',rows)
