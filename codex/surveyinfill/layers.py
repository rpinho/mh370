from report import *
import collections
for f in sorted(Path("data").glob("*.geojson")):
 d=json.load(f.open())['features']
 print(f,collections.Counter((a['geometry']['type'],a['properties']['kind']) for a in d))
 points=[]
 for a in d:
    p=a['properties'];g=a['geometry'];c=g['coordinates']
    if g['type']=='Point':points.append((dist(Q,c),p['what'],c,p.get('hours')))
    if g['type'] in ('MultiPolygon','Polygon'):
        if 'site' in p and p['site']!='site-1':continue
        polys=c if g['type']=='MultiPolygon' else [c]
        def check(fn):
            return any(fn(Q,poly[0]) and not any(fn(Q,h) for h in poly[1:]) for poly in polys)
        assert check(wind)==check(ray)
        edges=[(between(Q,x,y),x,y)for poly in polys for ring in poly for x,y in zip(ring,ring[1:])]
        best=min(edges)
        ds=min(minseg(Q,x,y)[0]for (dist1,_),x,y in edges if dist1<best[0][0]+.5)
        print('polygon',p['what'],'inside',check(ray),'edge distance',round(ds,3),best[1:])
 for q in sorted(points)[:5]:print('fix',q)
