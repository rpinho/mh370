import numpy as np, csv,hashlib,zipfile
from pyproj import Geod,Transformer
from scipy.interpolate import CubicSpline,PchipInterpolator
from pathlib import Path
g=Geod(ellps='WGS84')
ecef=Transformer.from_crs(4979,4978,always_xy=True)
target=(87.82659136,-37.94004827)
delay=8.027;C=299792458.
uplink=1646652500./C;dn=3615152500./C
ground=np.array([-2368800.,4881100.,-3342000.])
ideal=42164000*np.array([np.cos(np.deg2rad(64.5)),np.sin(np.deg2rad(64.5)),0])
def save(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
  w.writeheader()
  for line in rows:w.writerow({k:round(float(v),7)if isinstance(v,(float,np.floating))else v for k,v in line.items()})
def vec(x,y,h):
 return np.stack(ecef.transform(*np.broadcast_arrays(x,y,h)),-1)
def norm(x):return np.sqrt(np.sum(x*x,axis=-1))
def unit(x):return x/norm(x)[...,None]
def inner(a,b):return np.sum(a*b,axis=-1)
def frame(x,y):
 a,b=np.deg2rad(x),np.deg2rad(y)
 u=np.stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)],-1)
 e=np.stack([-np.sin(a),np.cos(a),0*a],-1)
 return np.stack([e,np.cross(u,e),u],-2)
def state(s,ep):
 p=np.array([18178400.,38050800.,390500.]);v=np.array([1.50,-1.58,-83.21])
 if ep=='linear':return p+s*v,v
 d=np.array([18177500.,38051700.,440000.])-p+600*v
 j=np.array([1.6,-1.51,-81.88])-v
 # d=a*T²+b*T³, j=2a*T+3b*T²
 T=-600
 a=(3*d-j*T)/T**2;b=(j*T-2*d)/T**3
 return p+s*(v+s*(a+s*b)),v+s*(2*a+s*3*b)
def terms(x,y,h,t,ep):
 S,V=state(-30.584+delay*t,ep)
 a=vec(x,y,h)
 r=unit(S-a);q=unit(ideal-vec(x,y,0))
 b=frame(x,y)
 coeff=inner(r[...,None,:],b)
 coeff[...,:2]-=inner(q[...,None,:],b[...,:2,:])
 coef0=112-uplink*inner(V,r)-dn*inner(V,unit(S-ground))
 clock=(norm(S-a)+norm(S-ground))*2.e6/C-495679
 return clock,coef0,uplink*coeff
def data():
 assert hashlib.sha256(Path('boeing.zip').read_bytes()).hexdigest()=='e400ac73478dff8698cd344a69d7969804f6adb0eb2121d5cacd3b58d63111db'
 with zipfile.ZipFile('boeing.zip')as z:
  for k in range(1,11):
   a=np.genfromtxt(z.open('Case %02d.csv'%k),skip_header=1,delimiter=',')
   assert np.all(np.diff(a[:,0])==1)and a[0,0]==0
   yield k,a[:,1:]*[1852.,1852.,.3048]
def paint(t,v):
 lo=np.minimum(np.floor(t).astype(int),len(v)-2)
 return v[lo]+(v[lo+1]-v[lo])*(t-lo)[...,None]
def curve(p,m):
 if m.startswith('s'):
  w=int(m[1]);v=(p[w:]-p[:-w])/w
  return lambda t:paint(t,p),lambda t:paint(t-w/2,v),w/2,len(p)-1-w/2
 H=(PchipInterpolator if m=='pch'else CubicSpline)(np.arange(len(p)),p)
 return H,H.derivative(),0,len(p)-1
def interval(p,method,n=1):
 f,v,a,b=curve(p,method)
 k=np.arange(np.floor(2*a),np.ceil(2*b)+1)/(2.)
 t=np.unique(np.r_[a,b-delay,k[(k>a)&(k<b-delay)],(k-delay)[(k>a+delay)&(k<b)]])
 t=np.unique(np.r_[t[:-1,None]+np.diff(t)[:,None]*np.arange(n)/n].ravel().tolist()+[b-delay])
 T=np.stack([t[:-1],(t[:-1]+t[1:])/2,t[1:]],axis=1)
 def bez(q):
  l,c,r=q[:,0],q[:,1],q[:,2]
  return np.stack([l,2*c-.5*(l+r),r],1)
 a0=v(T);a1=v(T+delay)
 b0=bez(a0);b1=bez(a1)
 assert max(norm(b0).max(),norm(b1).max())<400
 def positions(h):
  # Hermite-form cubic controls, exact on each polynomial cell
  if method.startswith('s'):return f(h)
  l,r=h[:,0],h[:,2];d=(r-l)[:,None]/3.
  return np.stack([f(l),f(l)+d*v(l),f(r)-d*v(r),f(r)],1)
 q0,q1=positions(T),positions(T+delay)
 return T,b0,b1,q0,q1
if __name__=='__main__':
 print('coeff',terms(*target,0,0,'hermite'),terms(*target,0,1,'hermite'))
 print('distances',[(k,norm(p[:,:2]-p[-1,:2]).max(),p[-1,2],np.diff(p,axis=0)[-1])for k,p in data()])
