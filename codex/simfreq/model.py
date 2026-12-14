from earlier import *
from scipy.interpolate import CubicSpline
from pyproj import Geod
import zipfile,hashlib
t0=19169.416;dt=8.027;t1=t0+dt
geod=Geod(ellps='WGS84')
def tracks():
 assert hashlib.sha256(Path('boeing.zip').read_bytes()).hexdigest()=='e400ac73478dff8698cd344a69d7969804f6adb0eb2121d5cacd3b58d63111db'
 with zipfile.ZipFile('boeing.zip') as z:
  for k in range(1,11):
   a=np.loadtxt(z.open(f'Case {k:02}.csv'),delimiter=',',skiprows=1)
   assert np.array_equal(a[:,0],np.arange(len(a)))
   yield k,a[:,1:]*[1852,1852,.3048]
def pairs(a,w,step):
 margin=w or 1;T=np.arange(margin,len(a)-1-margin-dt+1e-10,step)
 t=np.vstack([T,T+dt])
 if not w:
  z=CubicSpline(np.arange(len(a)),a);return T,z(t),z(t,1)
 def sample(v):return v[np.floor(t).astype(int)]*(1-t%1)[...,None]+v[np.ceil(t).astype(int)]*(t%1)[...,None]
 return T,sample(a),sample((np.roll(a,-w,0)-np.roll(a,w,0))/(2*w))
def lon(y,z,b0):
 sat=SAT(t0);r=(b0+495679)*C/2e6-norm(sat-perth)
 N=earth/np.sqrt(1-e2*np.sin(y*D)**2)
 a=(N+z)*np.cos(y*D);b=(N*(1-e2)+z)*np.sin(y*D)
 h=np.hypot(*sat[:2]);return (np.arctan2(sat[1],sat[0])+np.arccos((a*a+h*h+(sat[2]-b)**2-r*r)/(2*a*h)))/D
def calc(q,v,y0=-37.75,theta=0,b0=18400):
 z=q[:,:,2];dx,dy=(q[1,:,:2]-q[0,:,:2]).T
 a=theta*D
 y=np.full_like(z[0],float(y0));x=lon(y,z[0],b0)
 assert np.max(abs(timing(t0,x,y,z[0])-b0))<1e-5
 ang=np.arctan2(dx,dy)/D+theta
 x1,y1,_=geod.fwd(x,y,ang,np.hypot(dx,dy))
 b1=timing(t1,x1,y1,z[1])
 u,n,w=v.transpose(2,0,1)
 f=frequency(np.array([[t0],[t1]]),np.stack([x,x1]),np.stack([y,y1]),z,np.hypot(u,n)/K,np.arctan2(u,n)/D+theta,-38,down=-w)
 return x,x1,y1,b1,f[0],f[1]
def match(f,g,eps,hot,bias=0):
 r,s=182-f-bias,-2-g-bias
 if not hot:return np.maximum(abs(r),abs(s))<=eps
 return np.maximum(np.maximum(s-eps,r-eps-6),17)<=np.minimum(np.minimum(s+eps,r+eps),130)
def tm(b0,b1):
 a=(b0-18400)/63.;b=(b1-18380)/43.
 c=(b0-18422)/94.;d=(b1-18387)/30.
 return np.maximum.reduce([np.full_like(b,abs(a)),abs(b),abs(a*43+b*63)/np.hypot(43,63),np.full_like(b,abs(c)),abs(d),abs(c*30+d*94)/np.hypot(30,94)])
def summarize():
 for width,step in [(1,1),(1,.125),(2,.125),(0,.125)]:
  print('width and step',width,step)
  for k,a in tracks():
   T,q,v=pairs(a,width,step)
   x,u,w,b,f,g=calc(q,v)
   gap=f-g; timingok=tm(18400,b)
   print(k,len(T),round(float(gap.max()),2),int(((gap>=152)&(gap<=210)).sum()),*[int((match(f,g,eps,hot)&(timingok<=eps/13)).sum()) for eps in [13,6.5]for hot in [False,True]])
if __name__=='__main__':summarize()
