from pathlib import Path
import csv,datetime as dt,hashlib,sys
import numpy as np
from netCDF4 import Dataset
from pyproj import Geod
G=Geod(ellps='WGS84')
epoch=dt.datetime(1950,1,1)
def day(s):return (dt.datetime.fromisoformat(s)-epoch).total_seconds()/86400
def utc(t):return (epoch+dt.timedelta(seconds=round(float(t)*86400))).isoformat()
ta,tb=day('2014-11-01'),day('2015-08-01')
z1,z2=day('2014-12-03T03:26'),day('2014-12-03T10:53')
centers=[(55.53,-21.12),(57.55,-20.25)]
def distances(x,y):
 return [G.inv(np.full_like(x,cx,dtype=float),np.full_like(y,cy,dtype=float),x,y)[2]/1000 for cx,cy in centers]
def save(name,rows):
 if not rows:return
 with open(name+'.csv','w')as fp:
  w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def scan(paths):
 result=[];hits=[]
 for path in paths:
  p=Path('../raw')/Path(path).name
  assert p.exists()
  with Dataset(p)as f:
   assert f['JULD'].units.startswith('days since 1950-01-01')
   x,y,t=(f[k][:].astype(float).filled(np.nan)for k in ['LONGITUDE','LATITUDE','JULD'])
   if 'JULD_ADJUSTED'in f.variables:
    a=f['JULD_ADJUSTED'][:].filled(np.nan)
    t=np.where(np.isfinite(a)&(f['JULD_ADJUSTED_QC'][:]==b'1').filled(False),a,t)
   ok=np.isfinite(x+y)&(t>=ta)&(t<tb)&(abs(x)<=180)&(abs(y)<=90)
   ii=np.flatnonzero(ok)
   r,m=distances(x[ii],y[ii]) if len(ii) else (np.array([]),np.array([]))
   hascode='MEASUREMENT_CODE'in f.variables
   sel=np.minimum(r,m)<=100
   tw=(t[ii]>=z1)&(t[ii]<=z2)
   result.append(dict(path=path,count=len(ii),code=int(hascode),min_re=round(min(r,default=np.nan),3),min_ma=round(min(m,default=np.nan),3),within=int(sel.sum()),window=int(tw.sum()),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
   for j in np.flatnonzero(sel|tw):
    i=ii[j]
    def val(k):
     if k not in f.variables:return ''
     v=f[k][i]
     if np.ma.is_masked(v):return ''
     return v.item().decode() if v.dtype.kind=='S' else v.item()
    hits.append(dict(file=p.name,i=i,cycle=val('CYCLE_NUMBER'),utc=utc(t[i]),x=x[i],y=y[i],r=round(r[j],4),m=round(m[j],4),within=int(sel[j]),window=int(tw[j]),code=val('MEASUREMENT_CODE'),qc=val('POSITION_QC'),tqc=val('JULD_QC'),accuracy=val('POSITION_ACCURACY')))
 save('inventory',result);save('hits',hits)
 print('files',len(result),len(paths),'positions',sum(r['count'] for r in result),'hits',len(hits))
if __name__=='__main__':scan([r['path']for r in csv.DictReader(open('selection.csv'))if r['pick']=='1'])
