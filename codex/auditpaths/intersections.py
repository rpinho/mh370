from pathlib import Path
from pyproj import Geod
import json, numpy as np,csv,netCDF4 as nc,sys
from scipy.interpolate import RegularGridInterpolator
gd=Geod(ellps='WGS84')
st=json.load(open('stations.json'))
def tile(path):
 with nc.Dataset(path)as d:
  nx,ny=map(int,d['dimension'][:]);assert d['z'].node_offset==0
  x=np.linspace(*d['x_range'][:],nx);y=np.linspace(*d['y_range'][:],ny)
  z=np.array(d['z'][:].filled(np.nan),float).reshape(ny,nx)[::-1]
 return RegularGridInterpolator((y,x),-z,bounds_error=False,fill_value=np.nan)
def path(rec,step=100.):
 s=st[rec['station']];az,_,dist=gd.inv(s['lon'],s['lat'],rec['lon'],rec['lat']);total=dist+45000.
 r=np.linspace(0.,total,int(np.ceil(total/step))+1)
 x,y,_=gd.fwd(np.full_like(r,s['lon']),np.full_like(r,s['lat']),np.full_like(r,az),r)
 return r,y,x
if __name__=='__main__':
 tiles={f.stem:tile(f)for f in sorted(Path(sys.argv[1]).glob('hi_*.nc'))};rows=[]
 for f in sorted(Path('.').glob('*v2.jsonl')):
  for line in open(f):
   j=json.loads(line);r,y,x=path(j,1000.)
   for name,t in tiles.items():
    Y,X=t.grid
    if not np.any((y>=Y[0]-.01)&(y<=Y[-1]+.01)&(x>=X[0]-.01)&(x<=X[-1]+.01)):continue
    a,b,c=path(j,50.);z=t((b,c));m=np.isfinite(z)
    if not m.any():continue
    q=np.nanargmin(z)
    rows.append(dict(id=j['id'],tile=name,km=round(m.sum()*(a[1]-a[0])/1000,3),old_sill=round(j['sill_depth'],1),tile_min=round(z[q],1),lat=b[q],lon=c[q]))
 with open('paths.csv','w')as fp:
  w=csv.DictWriter(fp,list(rows[0]));w.writeheader();w.writerows(rows)
