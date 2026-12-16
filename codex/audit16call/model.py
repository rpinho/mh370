import numpy as np
from numpy.polynomial import Polynomial
from src.physics import predict_bfo_components,A_WGS84_KM
from b777_fuel import RealAtmosphere2014
start=67195.354
u,v,T,_=RealAtmosphere2014().sample(start,328.,7.5,94.4)
tas=.815*np.sqrt(1.4*287.05*T)
cases={'steady':(206.15,0.),'left25':(238.08,-1.0466),'right25':(174.23,1.0466),'symmetric25':(211.92,-1.0466),'left15':(224.5,-.6014),'northwest':(300.,0.)}
def evaluate(t,case,c,step=.25):
 track,omega=cases[case] if isinstance(case,str) else case
 p=Polynomial(c)
 q=p.integ()
 def kin(s):
  tr=track+omega*s
  r=np.radians(tr)
  x=s/30.5-1
  vert=p(x)*.00508
  ht=32800*.0003048+(q(x)-q(-1))*30.5*.00508e-3
  gs=u*np.sin(r)+v*np.cos(r)+np.sqrt(tas**2-vert**2-(u*np.cos(r)-v*np.sin(r))**2)
  return tr,vert,ht,gs
 grid=np.linspace(0.,61.,round(61/step)+1)
 mid=(grid[:-1]+grid[1:])/2
 tm,_,_,gm=kin(mid)
 scale=np.degrees(step*.001/A_WGS84_KM)
 lat=7.50+np.r_[0,np.cumsum(scale*gm*np.cos(np.radians(tm)))]
 lon=94.40+np.r_[0,np.cumsum(scale*gm*np.sin(np.radians(tm))/np.cos(np.radians((lat[:-1]+lat[1:])/2)))]
 tr,z,h,g=kin(t)
 return predict_bfo_components(t+start,np.interp(t,grid,lat),np.interp(t,grid,lon),h,g,tr,z,149.17176454541558).bfo_total
def rms(a):return float(np.sqrt(np.mean(a*a)))
