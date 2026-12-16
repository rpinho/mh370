"""New route construction through the conditional 00:11 states. Time from 19:00 UTC."""
from pathlib import Path
import csv,sys,os
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import least_squares
root=Path(os.environ.get('MH_ROOT','..')).resolve()
def read(p):
 with open(p) as f:return list(csv.DictReader(f))
def write(p,rows):
 with open(p+'.csv','w') as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:format(v,'.12g') if isinstance(v,(float,np.floating)) else v for k,v in row.items()})
K=1852/3600;D=np.pi/180;G=9.80665;C=299792458.
earth=6378137.;e2=1-(1-1/298.257223563)**2
def move(x,y,dx,dy,z):
 # Integrate along locally specified east/north distances at segment midpoint altitude.
 lat=y*D+np.cumsum(dy)/6350000
 def mid(y0,a):return (.5*(a+np.r_[y0,a[:-1]]))
 for _ in range(4):
  m=mid(y*D,lat);w=(1-e2*np.sin(m)**2)**-.5
  lat=y*D+np.cumsum(dy/(earth*(1-e2)*w**3+z))
 lon=x+np.cumsum(dx/(np.cos(m)*(earth*w+z)))/D
 return lon,lat/D
def xyz(x,y,h):
 x=x*D;y=y*D;r=earth/np.sqrt(1-e2*np.sin(y)**2)
 return np.stack([(r+h)*np.cos(y)*np.cos(x),(r+h)*np.cos(y)*np.sin(x),(r*(1-e2)+h)*np.sin(y)],axis=-1)
def norm(x):return np.linalg.norm(x,axis=-1)
def rowdot(a,b):return (a*b).sum(axis=-1)
def unit(a):return a/norm(a)[...,None]
SAT=CubicHermiteSpline([-2100.,2400,6000,9600,13200,18600,19200],
 [[18136700,38071800,1148500],[18145100,38067000,1206300],[18152100,38064000,1159700],[18159500,38061300,1033800],[18167200,38058300,837200],[18177500,38051700,440000],[18178400,38050800,390500]],
 [[1.88,-1.17,26.9],[1.89,-.92,-1.48],[2,-.77,-24.22],[2.12,-.76,-45.31],[2.11,-.96,-63.31],[1.6,-1.51,-81.88],[1.5,-1.58,-83.21]])
perth=np.array([-2368800.,4881100.,-3342000.]);ideal=42164000*np.array([np.cos(64.5*D),np.sin(64.5*D),0])
def timing(t,x,y,h):
 sat=SAT(t)
 return (norm(sat-xyz(x,y,h))+norm(sat-perth))*2e6/C-495679
def frequency(t,x,y,h,kt,course,correction,down=0.):
 sat=SAT(t);sv=SAT(t,1)
 xx=x*D;yy=y*D
 east=np.stack([-np.sin(xx),np.cos(xx),np.zeros_like(xx)],axis=-1)
 n=unit(xyz(x,y,h)-xyz(x,y,0));north=np.cross(n,east)
 v=east*(kt*K*np.sin(course*D))[...,None]+north*(kt*K*np.cos(course*D))[...,None]
 return 150+correction+(1646652500*(rowdot(unit(sat-xyz(x,y,h)),v-n*np.asarray(down)[...,None]-sv)-rowdot(unit(ideal-xyz(x,y,0)),v))-3615152500*rowdot(unit(sat-perth),sv))/C
