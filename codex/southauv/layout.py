import numpy as np
def parents(j,i,ref,geo):
 left,top,sx,sy=geo[:4]
 lx,ty,dx,dy=ref[:4]
 rows=[]
 for u,v in zip(j,i):
  x=np.arange(np.ceil(((lx+dx*u)-left)/sx-.5),np.ceil(((lx+dx*(u+1))-left)/sx-.5),dtype=int)
  y=np.arange(np.ceil((top-(ty-dy*v))/sy-.5),np.ceil((top-(ty-dy*(v+1)))/sy-.5),dtype=int)
  xx,yy=np.meshgrid(x,y)
  rows.append(np.stack([xx.ravel(),yy.ravel()],axis=1))
 return np.concatenate(rows).T
def needed(r,z):
 ref=[r.left,r.top,r.dx,r.dy,r.w,r.h]
 x,y=parents(z['j'],z['i'],z['ref'],ref)
 assert min(x)>=0 and max(x)<r.w and min(y)>=0 and max(y)<r.h
 return np.unique(y//512*r.cols+x//512)
if __name__=='__main__':
 import sys,os
 z=dict(np.load('blank.npz'))
 os.chdir(sys.argv[1]);sys.path.insert(0,os.getcwd())
 from raster import Raster
 for i in [0,1]:
  r=Raster(i,0)
  print(i,r.w,r.h,r.left,r.top,r.dx,r.dy,r.dtype,bytes(r.p.get(42113,[])))
  for k in needed(r,z):print(i,k,int(r.p[324][k]),int(r.p[325][k]))
