from pathlib import Path
import sys,csv,hashlib
import numpy as np
from pyproj import Geod
import h5py
G=Geod(ellps='WGS84')
def run(raw):
 rows=list(csv.DictReader(open('anchors.csv')))
 rows+=[dict(name='candidate',x='94.1292',y='5.3686')]
 n=len(rows)
 y=np.array([float(r['y'])for r in rows])
 x=np.array([float(r['x'])for r in rows])
 names=np.array([r['name']for r in rows])
 hashes={fn:d for d,fn in (line.split()for line in Path('RAW').read_text().splitlines())}
 def check(f):
  with open(f,'rb')as h:assert hashlib.file_digest(h,'sha256').hexdigest()==hashes[f.name]
  return h5py.File(f,'r')
 meta=[];obs=[];geo=[]
 for fn in sorted(k for k in hashes if k.startswith('VNP02DNB')):
  d=int(fn.split('.')[1][-3:])
  gf,=raw.glob('VNP03DNB.'+fn.split('.')[1]+'.*.nc')
  with check(gf)as gf,check(raw/fn)as of:
   data=gf['geolocation_data'];li=data['latitude'][:];lo=data['longitude'][:]
   # Coarse pass for independent coordinates, exact geodesic distances within a 32 km patch.
   lat0=li[::10,::10];lon0=lo[::10,::10]
   GQ=data['quality_flag'][:];OQ=of['observation_data/DNB_quality_flags'][:]
   rawobs=of['observation_data/DNB_observations'][:];moon=data['lunar_zenith'][:];zen=data['sensor_zenith'][:]
   scan=of['scan_line_attributes/scan_quality_flags'][:];mirror=gf['scan_line_attributes/HAM_side'][:]
   gscan=gf['scan_line_attributes/scan_quality'][:]
   sea=data['land_water_mask'][:]
   for k in range(n):
    D=(lat0-y[k])**2+(lon0-x[k])**2
    u,v=np.unravel_index(D.argmin(),D.shape)
    u*=10;v*=10
    if np.sqrt(D.min())>1:continue
    index=(slice(max(u-20,0),u+21),slice(max(v-20,0),v+21))
    dv=(li[index]-y[k])**2+(lo[index]-x[k])**2
    u,v=np.unravel_index(dv.argmin(),dv.shape)
    u+=index[0].start;v+=index[1].start
    if min(u,v,len(li)-1-u,li.shape[1]-1-v)<45 or dv.min()>.0002:continue
    p=(slice(u-45,u+46),slice(v-45,v+46))
    valid=(GQ[p]==0)&(OQ[p]==0)&(rawobs[p]>=0)&(rawobs[p]<.04)
    m=(u+np.arange(-45,46))//16
    valid&=((scan[m]==0)&(gscan[m]==0))[:,None]
    obs.append(np.where(valid,rawobs[p],np.nan))
    geo.append(np.stack((li[p],lo[p]),axis=0))
    meta.append([d,k,u,v,moon[u,v],zen[u,v],scan[u//16],mirror[u//16],sea[u,v],G.inv(x[k],y[k],lo[u,v],li[u,v])[2]])
   print('day',d,'available',len(meta),flush=True)
 np.savez_compressed('sites.npz',meta=meta,A=obs,geo=geo,names=names,x=x,y=y)
if __name__=='__main__':run(Path(sys.argv[1]))
