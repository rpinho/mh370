import re,sys,os
from pathlib import Path
import numpy as np
from scipy.interpolate import RegularGridInterpolator
folder=Path(__file__).resolve().parent
sys.path.insert(0,str((folder/'../../markrecovery/src').resolve()))
from audit import atm,other,G,R,ground,rates,tas,sound,start,move,root
from src.engines import VectorizedRK4Engine
def cube(product):
 arr=[]
 for name in ('uwnd','vwnd','air','hgt'):
  s=(folder/f'{product}_{name}.txt').read_text()
  t,p,y,x=[np.fromstring(k,sep=',')for k in re.findall(r'\.(?:time|level|lat|lon)\[\d+\]\n([^\n]+)',s)]
  assert t.tolist()==[1877472.,1877478.] and p.tolist()==[1000,925,850,700,600,500,400,300,250,200,150]
  g=np.full([len(q)for q in (t,p,y,x)],np.nan)
  for i,j,k,r in re.findall(r'^\[(\d+)\]\[(\d+)\]\[(\d+)\], (.+)$',s,re.M):
   g[int(i),int(j),int(k)]=np.fromstring(r,sep=',')
  assert np.isfinite(g).all()
  arr.append(g[:,::-1,::-1])
 return (t-t[0]+24,p[::-1],y[::-1],x),np.stack(arr,axis=4)
class Data:
 def __init__(self,product):
  self.axes,self.data=cube(product)
  self.fn=RegularGridInterpolator(self.axes,self.data)
 def get(self,t,fl,a,b,floor=1000):
  P=atm.fl_to_hpa(fl)
  assert np.min(P)>150
  return self.fn(tuple(np.broadcast_arrays(t,np.minimum(P,floor),a,b))).T
 def query(self,t,fl,a,b):
  u,v,T,h=self.get(t,fl,a,b)
  return u,v,T
data={k:Data(k)for k in ['R1','R2']}
def checks():
 D=data['R2']
 t,p,y,x=D.axes
 for i,key in enumerate(['u','v','T']):
  z=getattr(atm,key)[-2:,:,np.searchsorted(atm.lat,y)][:,:,:,np.searchsorted(atm.lon,x)]
  print(key,z.shape,abs(z-D.data[:,:5,:,:,i]).max())
 rng=np.random.default_rng(33777)
 fl,a,b=rng.uniform([250,-38,87],[395,-26,102],(8192,3)).T
 for t in (start,25.4,28.):
  error=abs(np.array(atm.query(t,fl,a,b))-np.array(D.query(t,fl,a,b)))
  print('upper',t,error.max(axis=1))
 print('low',np.median(np.array(atm.query(start,fl/3,a,b))-np.array(D.query(start,fl/3,a,b)),axis=1))
if __name__=='__main__':checks()
