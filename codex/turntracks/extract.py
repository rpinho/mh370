from weather import *
import numpy as np,csv,calendar
from datetime import datetime,timedelta
from pyproj import Geod
def parse(q):
 def f(i,j):
  v=q[i:j].strip()
  return int(v) if v else -9999
 assert q[108:112]==b' 165'
 return [f(0,4),f(4,6),f(6,8),f(8,12),f(12,17),f(17,23),f(26,27),f(27,28),f(124,126),f(126,128)]
def test():
 rng=np.random.default_rng(1234)
 g=Geod(ellps='WGS84')
 r=rng.uniform(-.001,.001,4096)
 for a in r:
  b=rng.uniform(0,360)
  t=rng.integers(0,2400);day=rng.integers(1,29)
  x,y,_=g.fwd(88.4,-37.2,b,1000+a)
  u,v=round(y*100),round(x*100)
  line=f'201410{day:2}{t:4}{u:5}{v:6}'.ljust(108)+' 165'+' '*12+' 5 0'
  p=parse(line.encode())
  assert p[:6]==[2014,10,day,t,u,v] and p[-2:]==[5,0]
  dt=datetime(2014,10,day)+timedelta(seconds=int(t)*36)
  assert round((dt-datetime(2014,10,1)).total_seconds()/36)==(p[2]-1)*2400+p[3]
  altered=dt+timedelta(hours=12)
  assert round((altered-datetime(2014,10,1)).total_seconds()/36)!=(p[2]-1)*2400+p[3]
  assert abs(g.inv(88.4,-37.2,x,y)[2]-1000-a)<1.e-6
  assert g.inv(88.4,-37.2,x+.1,y)[2]>5000
  assert abs(g.inv(88.4,-37.2,v/100,u/100)[2]-1000)<780
 print('4096 position, rounding and time controls')
def build():
 test()
 with open('region.csv','w')as f,open('receipts.csv','w')as h:
  w=csv.writer(f);w.writerow('date row year month day hour100 lat100 lon100 time_precision loc_precision pt dup'.split())
  b=csv.writer(h);b.writerow('month size sha256 reports extracted undated_in_region'.split())
  for date in dates:
   src=root/(date+'.gz')
   n=missing=within=0
   yr,mo=map(int,date.split('-'))
   prefix=f'{yr}{mo:2}'.encode()
   for n,q in enumerate(gzip.open(src),1):
    assert q[:6]==prefix
    if not q[12:17].strip() or not q[17:23].strip():continue
    if not -3950<=int(q[12:17])<=-3550 or not 8600<=int(q[17:23])<=9150:continue
    row=parse(q)
    if row[2]<1 or row[3]<0:missing+=1
    assert row[3]<2400 and row[2]<=calendar.monthrange(yr,mo)[1]
    within+=1;w.writerow([date,n,*row])
   with src.open('rb')as fh:sha=hashlib.file_digest(fh,'sha256').hexdigest()
   b.writerow([date,src.stat().st_size,sha,n,within,missing]);print(date,n,within,missing,flush=True)
if __name__=='__main__':build()
