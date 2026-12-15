import os,sys
from pathlib import Path
sys.path.insert(0,str(Path(os.environ['MH_ROOT']).resolve()/'lightwind'))
import wind as w
import numpy as np
from concurrent.futures import ProcessPoolExecutor
origin=w.light
def sample():
 rng=np.random.Generator(np.random.PCG64(750912))
 ang=rng.uniform(-180,180,2048)
 rad=np.sqrt(rng.uniform(100,2500,2048))*1000
 x,y,_=w.g.fwd(np.full(2048,origin[0]),np.full(2048,origin[1]),ang,rad)
 assert max(abs(w.g.inv(np.full(2048,origin[0]),np.full(2048,origin[1]),x,y)[2]-rad))<.0001
 assert min(abs(w.g.inv(np.full(2048,origin[0]),np.full(2048,origin[1]),x,np.roll(y,1))[2]-rad))>.0001
 return [(0,*origin,0.,0.)]+[(j+1,*p)for j,p in enumerate(zip(x,y,ang,rad))]
def run(q):
 i,x,y,angle,r=q
 w.light=(x,y)
 out=dict(i=i,x=x,y=y,angle=angle,r=r)
 for env in ('R1','R2'):
  for kind in ('tas','mach'):
   for n in (120,480):
    z=w.run((-37.75,env,kind,n))
    for k in ('max_delay','sq','max_freq','control'):
     out[f'{env}_{kind}_{n}_{k}']=z[k]
 return out
if __name__=='__main__':
 with ProcessPoolExecutor(5)as p:
  rows=[]
  for z in p.map(run,sample(),chunksize=5):
   rows.append(z)
   if len(rows)%200==1:print(len(rows),flush=True)
 w.e.write('displaced',rows)
