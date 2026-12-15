"""Measure ship track proximity, including transits. No assumed AUV reach."""
from pathlib import Path
from datetime import datetime, timezone
from audit import table
from pyproj import Geod
import numpy as np,shapely,json,csv,hashlib
sha='3e88c149b2a5e3a6bc64f89bc598e380b1e4585f'
files=['areas3','sc1','sc2','sc3','sc4','phase1','phase2','phase3']
def parse(file):
 return json.JSONDecoder().raw_decode((Path(file+'.js') if Path(file+'.js').exists() else Path('../seabed/'+file+'.js')).read_text().split('(',1)[1])[0]
def main():
 has_snapshot=Path("ais-snapshot.json").exists()
 geod=Geod(ellps='WGS84')
 areas=parse('areas3')['areas']
 names=['OI2018','OI2025A','OI2025B','ATSB','ATSBB','ATSBC']
 polygons={k:shapely.Polygon(areas[k][2]).buffer(0) for k in names}
 tracks=[]
 for fn in files[1:]:
  for ship,seq in parse(fn)['data'].items():
   for a,b in zip(seq,seq[1:]):
    t,u=(datetime.strptime(z[0],'%Y-%m-%d %H:%MZ') for z in [a,b])
    if (u-t).total_seconds()!=3600:continue
    tracks.append((fn,ship,a[0],a[2],a[1],b[2],b[1]))
 first=datetime(2026,12,6,tzinfo=timezone.utc).timestamp()
 last=datetime(2026,12,12,23,tzinfo=timezone.utc).timestamp()
 new=[v for v in json.load(open('ais-snapshot.json'))['vessels'][0]['fixes'] if first<=v[0]<=last] if has_snapshot else []
 if has_snapshot:assert len(new)==335 and new[-1][0]==last
 for a,b in zip(new,new[1:]):
  if 0<b[0]-a[0]<=3600:
   tracks.append(('dec26','ARMADA 86 05',datetime.fromtimestamp(a[0],timezone.utc).strftime('%Y-%m-%d %H:%MZ'),a[2],a[1],b[2],b[1]))
 f,s,t,x,y,a,b=map(np.array,zip(*tracks))
 kmph=geod.inv(x,y,a,b)[2]/1000
 kmph[f=='dec26']*=np.array([3600/(b[0]-a[0]) for a,b in zip(new,new[1:]) if 0<b[0]-a[0]<=3600])
 def local(lon,lat):
  az,_,m=geod.inv(np.full_like(lon,lo),np.full_like(lat,la),lon,lat)
  return np.stack([np.sin(np.radians(az)),np.cos(np.radians(az))])*m[None,:]/1000
 output=[]
 for r in csv.DictReader(open('audit.csv')):
  lo,la=float(r['lon']),float(r['lat'])
  p=local(x,y);delta=local(a,b)-p
  u=np.clip(-np.sum(p*delta,axis=0)/np.maximum(np.sum(delta**2,axis=0),1e-36),0,1)
  distance=np.linalg.norm(p+delta*u,axis=0)
  o=dict(id=r['id'],**{k:pol.covers(shapely.Point(lo,la)) for k,pol in polygons.items()})
  for group in ['sc','phase1','phase2','phase3']+(['dec26'] if has_snapshot else []):
   for cap in [8,50]:
    incl=(kmph<cap)&np.char.startswith(f,group)
    i=np.argmin(np.where(incl,distance,np.inf));assert incl[i]
    pre=f'{group}_{cap}'
    o.update({pre+'_km':round(distance[i],3),pre+'_UTC':t[i],pre+'_kph':round(kmph[i],2)})
  output.append(o)
  if r['method']=='unmarked':
   print(r['id'],[k for k in names if o[k]],*(val for k,val in o.items() if k.endswith('_km')))
 table('tracks.csv',output)
if __name__=='__main__': main()
