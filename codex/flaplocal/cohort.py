from pathlib import Path
import csv,datetime as dt,hashlib,numpy as np
from pyproj import Geod
G=Geod(ellps='WGS84')
def load(name):
 p=Path('../../drift')/name
 with open(p,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==next(s.split()[0]for s in open('inputs.sha256')if s.split()[-1]==name)
 with open(p)as f:
  for r in csv.DictReader(f):
   if r['ID']:yield r
def write(n,rs):
 with open(n+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rs[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rs)
if __name__=='__main__':
 q=[r for r in load('near.csv')if '1994'<=r['time']<'2016' and '1971'<r['drogue_lost_date']<r['time']]
 x,y=np.array([[float(r['longitude']),float(r['latitude'])]for r in q]).T
 d=G.inv(x,y,x*0+92.2495901109383,y*0-35.5550457266654)[2]/1000
 z={}
 for i in np.argsort(d,kind='stable'):
  r=q[i]
  if d[i]>50:break
  k=r['ID'];z.setdefault(k,dict(id=k,start=r['time'],x=x[i],y=y[i],distance=round(d[i],5),lost=r['drogue_lost_date'],stop=(dt.datetime.fromisoformat(r['time'][:-1])+dt.timedelta(days=15)).isoformat()+'Z',lon='',lat='',source=''))
 assert len(z)==26
 for name in ['near.csv','tracks0.csv','tracks80.csv','tracks160.csv']:
  for r in load(name):
   if r['ID']not in z:continue
   h=z[r['ID']]
   if r['time']==h['stop']:
    assert h['lon']in ['',r['longitude']] and h['lat']in ['',r['latitude']]
    h.update(lon=r['longitude'],lat=r['latitude'],source=name)
 write('cohort',list(z.values()))
