"""Audit observer-traced proposal as independent geometry, not coverage."""
import csv, io, json, zipfile, hashlib, random, math
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timedelta, timezone
from shapely.geometry import Polygon, mapping
from pyproj import Geod, Transformer
import numpy as np
RAW=Path('raw')
geod=Geod(ellps='WGS84')
xy=Transformer.from_crs("EPSG:4326","+proj=laea +lat_0=-35 +lon_0=93 +datum=WGS84 +units=km",always_xy=True).transform

def readkml(path):
    with zipfile.ZipFile(path) as z:
        data=z.read(next(n for n in z.namelist() if n.lower().endswith(('.kmz','.kml')) and not n.startswith('__MACOSX')))
    if data.startswith(b'PK'):
        data=zipfile.ZipFile(io.BytesIO(data)).read('doc.kml')
    for pm in ET.fromstring(data).iterfind('.//{*}Placemark'):
        coords=pm.findtext('.//{*}coordinates')
        if coords:
            yield pm.findtext('{*}name'),[tuple(map(float,s.split(',')[:2])) for s in coords.split()]

def proposals():
    for name,coords in readkml(next(RAW.glob("Search*.zip"))):
        if name=='Ocean Infinity proposed 2024 area':
            yield coords

def positions():
    for i,file in enumerate(Path("archives.txt").read_text().splitlines()[1:],1):
        for name,coords in readkml(RAW/Path(file).name):
            if name=='Trajectory':continue
            assert len(coords)==1, name
            t=datetime.strptime(name[:17],'%Y-%m-%d %H:%MZ').replace(tzinfo=timezone.utc)
            yield i,t,*coords[0]

def geometry():
    from shapely.geometry import LineString
    # These are open lines. Both candidate closures are invented.
    out=[];stats=[]
    for side,c in zip(('SE','NW'),proposals(),strict=True):
        assert len(c)==17 and c[0]!=c[-1]
        out.append(dict(type='Feature',geometry=mapping(LineString(c)),properties=dict(
            source='MH370-CAPTION Search areas.kmz Jan 2026',status='open observer trace of 2024 proposal, no sonar',side=side)))
        z=np.array([complex(*xy(*p)) for p in c])
        # Transport the shape of the long outside edge to the missing edge
        # by a similarity transform matching both ends.
        w=(z[1:-1]-z[1])/(z[-2]-z[1])*(z[-1]-z[0])+z[0]
        chord=Polygon([(p.real,p.imag) for p in z])
        curved=Polygon([(p.real,p.imag) for p in [*z,*w[-2:0:-1]]])
        assert chord.is_valid and curved.is_valid
        ellipsoidal=abs(geod.geometry_area_perimeter(Polygon(c))[0])/1e6
        assert abs(chord.area-ellipsoidal)<3
        stats.append([side,geod.inv(*c[0],*c[-1])[2]/1000,ellipsoidal,chord.area,curved.area,chord.symmetric_difference(curved).area])
    Path('proposed_open_lines.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=out),indent=2)+'\n')
    with open('closures.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['side','missing_km','geodesic_closure_km2','LAEA_chord_km2','LAEA_curve_km2','LAEA_disagreement_km2'])
        w.writerows([s,*[round(x,3) for x in row]] for s,*row in stats)

def checks():
    from shapely.geometry import LineString
    from collections import Counter
    for row in Path('sha256.txt').read_text().splitlines():
        digest,file=row.split('  ')
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest
    assert '7,236.40' in Path('raw/by15c.html').read_text()
    assert '870.91' in Path('raw/day14c.html').read_text()
    assert '7,428.54' in Path('raw/rtm.html').read_text()
    assert Counter(i for i,*_ in positions())=={1:610,2:798,3:857}
    t3=[t for i,t,*_ in positions() if i==3]
    assert all(t2-t1==timedelta(hours=1) for t1,t2 in zip(t3,t3[1:]))
    assert abs((15000-7428.54)-7571.46)<1e-6
    random_gen=random.Random(20261213)
    errors=[]
    for _ in range(2048):
        ang=random_gen.uniform(0,2*math.pi)
        u=np.array([math.cos(ang),math.sin(ang)])
        r=random_gen.uniform(1.,12.)
        d=random_gen.uniform(2.,120.)
        a,b,c=[u*x for x in [0.,80.,80.+d]]
        base=LineString([a,b]).buffer(r,quad_segs=24)
        segment=LineString([b,c]).buffer(r,quad_segs=24)
        expected=2*r*d
        e=abs(segment.difference(base).area/expected-1)
        errors.append(e)
        # Same total union after day-order scrambling, zero addition.
        assert base.difference(base.union(segment)).area<1.e-7
        # Zero-advance control: return on already-covered ground.
        repeat=LineString([b,a]).buffer(r,quad_segs=24)
        assert repeat.difference(base).area<1.e-7
        # Scrambled gross masks ignore the pre-covered seam and must fail.
        assert segment.area-expected>2*r*r
    assert max(errors)<1.e-8
    print('2048 linear additions, repeats and inclusion-order controls passed, max relative error %.3g'%max(errors))

if __name__=='__main__':
    checks()
    geometry()
