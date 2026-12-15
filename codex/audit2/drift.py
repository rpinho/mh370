"""Independent read of NOAA subsets, no extraction."""
from pathlib import Path
from pyproj import Geod
from datetime import datetime
import sys,tarfile,io,csv
p=Path(sys.argv[1] if len(sys.argv)>1 else '../drift/deliver')
sphere=Geod(a=6371000,f=0)
wgs=Geod(ellps='WGS84')
sites={'A':(92.69278,-34.81045),'B':(92.70389,-34.81773),'C':(92.62271,-34.78569),'W':(91.24056,-35.69682),'SE':(92.435,-35.87045)}
def distance(a,b,ellip=sphere):return ellip.inv(*a,*b)[2]/1000
def process(f):
    reader=csv.DictReader(io.TextIOWrapper(io.BytesIO(f.read())))
    next(reader)
    for r in reader:
        yield r['ID'],datetime.fromisoformat(r['time'].rstrip('Z')),(float(r['longitude']),float(r['latitude'])),r['drogue_lost_date']
epoch=datetime(2014,3,8)
with tarfile.open(p/'observations.tar.xz','r|xz') as tar:
    buf={key:[] for key in ('64052','300234066023030')}
    for file in tar:
        rows=process(tar.extractfile(file))
        if file.name=='near.csv':
            dates=[];buoys=set()
            for b,t,location,d in rows:
                dates.append(t)
                buoys.add(b)
                assert 88<=location[0]<=97 and -39<=location[1]<=-31
            last=max(t for t in dates if t<epoch)
            nxt=min(t for t in dates if t>=epoch)
            print('records, IDs, last and next, time gap',len(dates),len(buoys),last,nxt,nxt-last)
            assert last==datetime(2014,2,7) and nxt==datetime(2014,4,22,6)
        elif file.name=='march.csv':
            positions=list(rows)
            assert all(r[1]==epoch for r in positions)
            print('regional snapshot size',len(positions))
            for name,point in sites.items():
                val=min((distance(point,pt),b,pt,d,distance(point,pt,wgs)) for b,t,pt,d in positions)
                print(name,'sphere km, buoy, position, lost drogue, WGS84 km',*val)
                assert val[1]=='101706'
        else:
            for row in rows:
                if row[0] in buf:buf[row[0]].append(row)
    for tag,data in buf.items():
        data.sort()
        for name in (['A','W'] if tag=='64052' else ['SE']):
            for geo in (sphere,wgs):
                start=next(i for i,z in enumerate(data) if distance(z[2],sites[name],geo)<=50)
                time=data[start][1]
                dest=(55.5,-21.1)
                times=[(q[1]-time).total_seconds()/86400 for q in data[start:] if distance(q[2],dest,geo)<=300]
                print(tag,name, 'WGS84' if geo is wgs else 'sphere',time,min(times),min(distance(z[2],dest,geo) for z in data[start:]))
                assert datetime.fromisoformat(data[start][3].rstrip('Z'))<time
