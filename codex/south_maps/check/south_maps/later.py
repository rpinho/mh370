from masks import *
from datetime import timezone
def december():
 v=json.load(open(root/'north'/'ais.json'))['vessels'][0]
 t0=datetime(2026,12,6,tzinfo=timezone.utc).timestamp();t1=datetime(2026,12,12,23,tzinfo=timezone.utc).timestamp()
 fixes=[a for a in v['fixes'] if t0<=a[0]<=t1]
 assert len(fixes)==335 and fixes[-1][0]==t1
 rows=[]
 for name,x,y in points():
  tr=project(x,y);p=sh.Point(0,0);trips=[]
  for a,b in zip(fixes,fixes[1:]):
   if not 0<b[0]-a[0]<=3600:continue
   line=sh.LineString([tr.transform(q[2],q[1]) for q in (a,b)])
   kph=line.length*3.6/(b[0]-a[0])
   trips.append((line.distance(p)/1000,kph,a,b))
  for cap in (8,50):
   q,s,a,b=min(f for f in trips if f[1]<cap)
   rows.append(dict(name=name,source='Dec',cap=cap,km=round(q,3),speed=round(s,3),ship=v['name'],utc=datetime.fromtimestamp(a[0],timezone.utc).isoformat(),lon=a[2],lat=a[1],toLon=b[2],toLat=b[1]))
 save('december',rows)
if __name__=='__main__':december()
