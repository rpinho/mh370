"""Secondary overlay. Uses independent seventh arc, prior footprint files, no posterior."""
import json,csv
from pathlib import Path
import shapely as sh
from shapely.ops import polylabel
import pyproj
from navigation import save,arc
m=Path('../mh370')
laea=pyproj.CRS('+proj=laea +lat_0=-35 +lon_0=93 +datum=WGS84 +units=m')
tr=pyproj.Transformer.from_crs(4326,laea,always_xy=True)
rev=pyproj.Transformer.from_crs(laea,4326,always_xy=True)
def p(g): return sh.transform(g,tr.transform,interleaved=False)
def load(name):
    features=json.loads((m/(name+'.geojson')).read_text())['features']
    layers={'atsb_coverage':{'deeptow','dhj','gophoenix','auv'},'oi_coverage':{'oi2018','oi2025p0','oi2025p1','oi2025p2'}}[name]
    chosen=[f for f in features if f['properties']['layer'] in layers]
    assert {f['properties']['layer'] for f in chosen}==layers
    assert all(f['geometry']['type'] in ('Polygon','MultiPolygon') for f in chosen)
    return sh.union_all([p(sh.make_valid(sh.geometry.shape(f['geometry']))) for f in chosen])
cover=sh.union_all([load('atsb_coverage'),load('oi_coverage')])
def line(h=10000,e=0):
    return p(sh.LineString([(arc(-i/100,h,e),-i/100) for i in range(3150,3751)]))
def main():
    box=p(sh.segmentize(sh.box(86,-36,103,-33),.02))
    out=[]
    for h,e in [(10000,0),(5000,0),(10000,-60),(10000,60)]:
        al=line(h,e)
        for nm in [15,19.83737,25]:
            ring=box.intersection(al.buffer(nm*1852))
            for b in [0,2]:
                residual=ring.difference(cover.buffer(1000*b))
                parts=sorted(sh.get_parts(residual),key=lambda g:-g.area)
                lead=[0.,None,None]
                if parts and parts[0].area>0:
                    q=polylabel(parts[0],tolerance=50)
                    lead=[parts[0].area/1e6,*rev.transform(q.x,q.y)]
                out.append([36,33,h,e,nm,b,ring.area/1e6,residual.area/1e6,*lead])
                print(h,e,nm,b,round(residual.area/1e6),lead)
    save('gaps','south north h_m bto_shift_us half_width_nm buffer_km footprint_km2 outside_km2 largest_km2 center_lon center_lat',out)
    sweep=[]
    pre=box.difference(cover.buffer(2000))
    east=sh.Polygon([*line().coords,p(sh.Point(110,-37.5)).coords[0],p(sh.Point(110,-31.5)).coords[0]])
    for e in range(-60,61,2):
        al=line(10000,e)
        for west,eastnm in [(25.,25.),(27.5,25.)]:
            # line runs north to south, left is east
            ring=sh.union_all([al.buffer(-west*1852,single_sided=True),al.buffer(eastnm*1852,single_sided=True)])
            subset=pre.intersection(ring)
            outwards=subset.intersection(east).area/1e6
            inwards=subset.area/1e6-outwards
            sweep.append([e,west,eastnm,inwards,outwards])
    save('sweep','offset_us west_nm east_nm inward_km2 outward_km2',sweep)
    for width in [25.,27.5]:
        print('Largest offset with more area inside',width,max(x[0] for x in sweep if x[1]==width and x[3]>x[4]))
if __name__=='__main__': main()
