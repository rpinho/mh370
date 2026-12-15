import sys,os
from pathlib import Path
base=Path(os.environ['MH_ROOT']).resolve()
sys.path[:0]=[str(base/'displaced'),str(base/'lightcall')]
import move as m, early as e
from split import route
e.L.route=route
import numpy as np
from concurrent.futures import ProcessPoolExecutor
def samples():
 rng=np.random.Generator(np.random.PCG64(9131999))
 a=rng.uniform(-180,180,2048)
 r=np.sqrt(rng.uniform(0,100,2048))*1000
 x,y,_=m.w.g.fwd(np.full(2048,m.origin[0]),np.full(2048,m.origin[1]),a,r)
 assert max(abs(m.w.g.inv(np.full(2048,m.origin[0]),np.full(2048,m.origin[1]),x,y)[2]-r))<.0001
 yield (0,*m.origin,0.,0.)
 for i,z in enumerate(zip(x,y,a,r)):yield (i+1,*z)
 for i,(xx,yy)in enumerate(((94.12879,5.36613),(94.12915,5.36855)),1):
  az,_,d=m.w.g.inv(*m.origin,xx,yy)
  yield (-i,xx,yy,az,d)
def later():
 with ProcessPoolExecutor(5)as p:
  rs=[]
  for z in p.map(m.run,samples(),chunksize=4):
   rs.append(z)
   if len(rs)%400==1:print('later',len(rs),flush=True)
  m.w.e.write('late',rs)
def earlier():
 rs=[r for r in m.w.e.read('late.csv')if max(float(r[c+'_480_max_delay'])for c in e.cols)<=58]
 print('early inputs',len(rs),flush=True)
 with ProcessPoolExecutor(5)as p:
  out=[]
  for z in p.map(e.solve,[(r,c,sm)for r in rs for sm in (0,1)for c in e.cols],chunksize=5):
   out.append(z)
   if len(out)%1200==1:print('early',len(out),flush=True)
  m.w.e.write('early',out)
if __name__=='__main__':
 if '--resume' not in sys.argv:later()
 earlier()
