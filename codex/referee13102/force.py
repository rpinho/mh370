import numpy as np
from scipy.interpolate import RegularGridInterpolator
G=9.80665
M=174369.
S=427.8
K=1852/3600.
F=.3048/60
tt=1169.416
def rho(h):
 t=288.15-.0065*h
 return 101325*(t/288.15)**(G/(.0065*287.05287))/(287.05287*t)
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
def dot(a,b):return np.sum(a*b,axis=-1)
def balance(a,v,h):
 # a is ground acceleration, v is air velocity, z positive up.
 f=a+[0,0,G]
 direction=unit(v)
 along=dot(f,direction)
 lift=np.linalg.norm(f-direction*along[:,None],axis=1)/G
 q=.5*rho(h)*dot(v,v)*S/(M*G)
 cl=lift/q
 drag=q*(.024+.047*cl**2)
 return along/G+drag,lift,cl,drag,q
def field(z,k,blur=0.):
 if k=='still':return lambda t,x,y,h:np.zeros((len(t),3))
 nx,ny,nz,x0,y0,dx,span=z[k+'axes']
 interp=RegularGridInterpolator((np.array([0.,span]),y0+dx*np.arange(ny),x0+dx*np.arange(nx)),z[k])
 def query(t,x,y,h):
  s=interp(np.column_stack((t+tt,y,x)))
  assert np.all(np.diff(s[:,:,0],axis=1)>0)and np.all(s[:,-1,0]>h)
  i=np.clip((s[:,:,0]<=h[:,None]).sum(1)-1,0,int(nz)-2)
  r=np.arange(len(t));lo=s[r,i];hi=s[r,i+1]
  frac=np.maximum(0,(h-lo[:,0])/(hi[:,0]-lo[:,0]))
  return np.column_stack((lo[:,1:]+frac[:,None]*(hi[:,1:]-lo[:,1:]),np.zeros(len(t))))
 if blur:return lambda t,x,y,h:np.mean([query(t,x,y,h+d)for d in np.linspace(-blur,blur,9)],axis=0)
 return query
def mid(arr):return (arr[1:]+arr[:-1])/2
def path(s,k,tab,blur=0.):
 t,h,tas,heading,e,n,sink=tab.T
 dt=np.diff(t)
 assert np.all(dt>0)
 hd=np.deg2rad(heading+275)
 vh=np.sqrt((tas*K)**2-(sink*F)**2)
 air=np.column_stack([vh*np.sin(hd),vh*np.cos(hd),-sink*F])
 x0,y0=92.40658142440816,-34.95072296557986
 wind=field(s,k,blur)
 x=np.full_like(t,x0);y=np.full_like(t,y0)
 def reverse(w):return np.r_[-np.cumsum(w[::-1])[::-1],0.]
 # Integrate velocity fields directly and compare to the independently supplied tabulated position differences.
 for _ in range(6):
  vel=air+wind(t,x,y,h)
  den=1-.0066943799901413165*np.sin(np.radians(y))**2
  RN=6378137/np.sqrt(den);RM=RN*(1-.0066943799901413165)/den
  u=vel[:,0]/((RN+h)*np.cos(np.radians(y)))
  v=vel[:,1]/(RM+h)
  xx=x0+np.rad2deg(reverse(dt*mid(u)));yy=y0+np.rad2deg(reverse(dt*mid(v)))
  err=abs(xx-x).max()+abs(yy-y).max();x=xx;y=yy
 assert err<1e-8,err
 return x,y,air,wind(t,x,y,h)
