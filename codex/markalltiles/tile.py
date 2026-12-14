import os,sys
from pathlib import Path
sys.path.insert(0,str(Path('../../markstriptest/src').resolve()))
from rebuild import *
from contextlib import chdir
sys.path.insert(0,str(Path('../../seabed').resolve()))
from raster import Raster
with chdir('../../seabed'): ras=[Raster(i,3)for i in range(4)]
def scan(r,x,y):
 ix,iy=r.xy(x,y)
 inside=(ix>=0)&(ix<r.w)&(iy>=0)&(iy<r.h)
 loc=np.flatnonzero(inside)
 j,k=ix[loc],iy[loc]
 b=(k//512)*r.cols+j//512
 order=np.argsort(b,kind='stable')
 blocks=b[order]
 edges=np.r_[0,np.flatnonzero(np.diff(blocks))+1,len(order)]
 z=np.full(x.size,-1,dtype=np.int32)
 for a,h in zip(edges[:-1],edges[1:]):
  if h==a:continue
  p=order[a:h]
  z[loc[p]]=r.block(int(blocks[a]))[k[p]%512,j[p]%512]
 return z
def run(level,offset=.5):
 t=(np.arange(level)+offset)*2/level
 si,di=np.meshgrid(u.S_CENTERS,u.D_CENTERS,indexing='ij')
 i,j=np.meshgrid(t-1,t-1)
 m=level**2
 pieces=[]
 for a,h in [(0,90),(90,180),(180,270),(270,360),(360,430)]:
  ss=(si[a:h].ravel()[:,None]+i.ravel()).ravel()
  dd=(di[a:h].ravel()[:,None]+j.ravel()).ravel()
  y,x=arc.sd_to_latlon(ss,dd)
  vis=np.zeros(len(x),bool);group=[]
  for r in ras:
   z=scan(r,x,y)
   v=(z>0)&(z!=256)
   group.append(v.reshape(-1,m).mean(1));vis|=v
  near=u.query_armada_cleared(y,x,tree)
  p=s.contains_xy(strip,x,y)
  orig=s.contains_xy(box,x,y)
  old=s.contains_xy(early,x,y)
  masks=[p,orig,old,near,vis,vis&p,vis&orig]
  joint=np.bincount((16*(np.arange(len(x))//m)+vis+2*p+4*orig+8*near),minlength=16*len(x)//m).reshape(-1,16)/m
  pieces.append(np.column_stack([*group,*[q.reshape(-1,m).mean(1)for q in masks],joint]))
 return np.concatenate(pieces).reshape(*shp,-1)
def test():
 rng=np.random.default_rng(299)
 for r in ras:
  x=r.left+r.dx*rng.uniform(-100,r.w+100,4096);y=r.top-r.dy*rng.uniform(-100,r.h+100,4096)
  z=scan(r,x,y)
  assert (z==r.sample(x,y)).all()
  valid=(z>0)&(z!=256)
  print('native decoder',r.i,len(z),valid.sum(),flush=True)
  assert valid.sum()>10 and np.any(z!=np.roll(z,1))
if __name__=='__main__':
 test()
 s.prepare(strip);s.prepare(box);s.prepare(early)
 for m,offset in [(5,.5),(10,.5),(10,.25),(10,.75),(20,.5)]:
  z=run(m,offset)
  assert abs(z[:,:,11:].sum(2)-1).max()<1e-10
  assert abs(z[:,:,11:][:,:,1::2].sum(2)-z[:,:,8]).max()<1e-10
  print(m,offset,'mean image visible',z[:,:,8].mean(),z[225:230,45:50,8].mean(),flush=True)
  np.save('tiles%d_%02d.npy'%(m,int(offset*100)),z)
