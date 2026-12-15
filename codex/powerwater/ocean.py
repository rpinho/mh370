import sys,os
from pathlib import Path
base=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(base/'terminalfootprint'))
import spatial as s,overlay
from concurrent.futures import ProcessPoolExecutor
import numpy as np,csv
def tests():
 rng=np.random.default_rng(1012);B=rng.uniform(.1,.6,4096);R=rng.uniform(0,.08,len(B));A=B-R*s.end
 k=1.e-5
 for m in s.names:
  a,d,phi=s.angle(0,A,B,m)
  assert np.max(abs(a-B))<1e-10 and np.max(abs(d-R))<1e-10
  assert np.max(abs((s.angle(k,A,B,m)[0]-a)/k-R))<1e-6
  assert not (abs(d-np.roll(R,1))<1.e-9).any()
def starts():
 tests()
 raw=list(csv.DictReader(open('verified.csv')))
 data=[]
 for p in raw:
  if (p['tau'],p['tight'],p['passed'])!=('12','1','1'):continue
  k=p['id'].split('-')[1].split('_')[1]
  h,x,y,ve,vn,a,b=[float(p[z])for z in ('h1','x1','y1','east1','north1','a','b')]
  assert abs(np.deg2rad(b)-float(p['g1']))<1e-9 and abs(np.deg2rad(b-a)/s.end-float(p['dg1']))<1e-9
  _,_,wx,wy=s.atmosphere('R1')(s.end,x,y,h/(1+h/s.c.R))
  assert abs(np.hypot(ve-wx,vn-wy)*np.tan(np.deg2rad(b))-float(p['sink1']))<.001
  data.append(dict(h=h,x=x,y=y,ve=ve,vn=vn,a=a,b=b,w='R1',kind=k,sec=120,source=p['i']))
 assert len(data)==39
 return data
if __name__=='__main__':
 data=starts();s.e.write('starts',data)
 jobs=[(i,r,m) for i,r in enumerate(data)for m in s.names]
 with ProcessPoolExecutor(5) as pool:rows=list(pool.map(s.direct,jobs,chunksize=3))
 s.e.write('flight',rows)
 print('energy',max(q['err'] for q in rows))
 overlay.assess(rows,'mapped')
