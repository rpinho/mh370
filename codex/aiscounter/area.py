from pathlib import Path
import csv,numpy as np
from pyproj import Transformer
T=Transformer.from_crs(4326,32745,always_xy=True)
R=Transformer.from_crs(32745,4326,always_xy=True)
origin=np.array(T.transform(87.82659136336476,-37.940048265174596))
def xy(u,v,angle=55.5563):
 a=np.radians([angle,angle+90]);matrix=np.stack([np.sin(a),np.cos(a)],1)
 p=origin+np.stack(np.broadcast_arrays(u,v),-1)@matrix
 return R.transform(p[...,0],p[...,1])
def needs(ref):
 u,v=np.meshgrid(np.arange(-20300,20301,150),np.arange(-17300,17301,150))
 x,y=xy(u,v);l,t,dx,dy,w,h=ref[1]
 a=np.floor((x-l)/dx).astype(int);b=np.floor((t-y)/dy).astype(int)
 blocks=set((((b//512)*int((w+511)//512)+(a//512))).ravel())
 print('needed blocks',len(blocks))
 return [[],sorted(blocks)]
def coverage():
 import shapely as s
 ref=np.load('tiles.npz')['ref'];blocks=set(needs(ref)[1])
 u,v=np.meshgrid(np.arange(-20000,20001,100),np.arange(-17000,17001,100))
 b=(abs(u)==20000)|(abs(v)==17000)
 x,y=xy(u[b],v[b]);hull=s.convex_hull(s.multipoints(np.stack([x,y],1))).buffer(.0002)
 L,T,dx,dy,w,H=ref[1]
 n=int((w+511)//512)
 a,b,c,d=hull.bounds
 found=[]
 for i in range(int((T-d)/dy)//512,int((T-b)/dy)//512+1):
  for j in range(int((a-L)/dx)//512,int((c-L)/dx)//512+1):
   q=s.box(L+j*512*dx,T-(i+1)*512*dy,L+(j+1)*512*dx,T-i*512*dy)
   if s.intersects(hull,q):found.append(i*n+j)
 print('all source tiles intersecting buffered control rectangle',len(found),'missing',set(found)-blocks)
 assert not set(found)-blocks
if __name__=='__main__':coverage()
