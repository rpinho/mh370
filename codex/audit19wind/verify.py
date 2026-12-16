import forcing
import numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI
a=forcing.load()
table=np.loadtxt('paths.csv',delimiter=',',skiprows=1)
init=np.loadtxt('launch.csv',delimiter=',',skiprows=1)
P=(init[:,1]-1j*init[:,0])
curr=a['ocean']
# Use complex east/north velocities and interpolate with a library on an independently constructed grid.
curr=np.where(curr==-32768,np.nan,curr*.0003051851)
interp=RGI((a['t'],np.linspace(-47,-13,341),np.linspace(60,122,621)),curr[...,0]+1j*curr[...,1])
w=a['wind'].astype(float)
w=np.moveaxis(w[...,0]+1j*w[...,1],0,-1)
def direction(x):
 return np.divide(x,abs(x),out=np.zeros_like(x),where=x!=0)
def velocity(t,p):
 winds=wind((p.imag,p.real))
 instantaneous=winds[:,:,i-start]
 mean=winds.mean(-1)
 avgdir=direction(winds).mean(-1)
 d=direction(mean)
 d[0]=direction(instantaneous[0])
 d[[2,4]]=avgdir[[2,4]]
 mean[:3]=instantaneous[:3]
 flow=interp((t,p.imag,p.real))
 m=flow+.012*mean+.1*np.exp(1j*np.pi/9)*d
 return (m.real/np.cos(p.imag*np.pi/180)+1j*m.imag)*86400/111195.0802
p=np.tile(P,(5,1))
for i in range(460):
 if i in (0,96,216,340):
  start=i
  end={0:96,96:216,216:340,340:460}[i]
  wind=RGI((a['y'],a['x']),w[:,:,i:end])
 mid=p+.125*velocity(i/4,p)
 p+=.25*velocity(i/4+.125,mid)
 if i+1 in (120,240,360,460):
  q=table[(table[:,0]==6)&(table[:,1]==(i+1)/4),3:13]
  e=abs(p-(q[:,::2]+1j*q[:,1::2]).T)
  print((i+1)/4,len(e.ravel()),e.max(),flush=True)
  assert np.isfinite(e).all() and e.max()<1e-4
