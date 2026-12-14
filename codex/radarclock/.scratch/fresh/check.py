import numpy as np
from pyproj import Geod
G=Geod(ellps='WGS84')
rng=np.random.default_rng(11485)
N=4096
# Intervals in seconds from 17:06:43.
d=np.array([175.3,11.1,282.,173.5,46.4])
q=np.array([.05,.05,.5,.05,.05])
s=np.array([478,470,510,502,494])
w=np.array([14,19,13,14,9])
v=s+w
time=lambda d,v:d*3600/v
bounds=np.array([time(d-q,v+1),time(d,v),time(d+q,v-1)])
print('leg seconds and cumulative projected UTC in seconds from 18 UTC')
print(np.round(bounds,2));print(np.round(np.cumsum(bounds,axis=1)-3197,2))
h=[.36,.023,.54,.34,.092]
print('decimal hour cumulative projected UTC, seconds from 18 UTC',np.round(3600*np.cumsum(h)-3197,2))
print('seg4 and 5 decimal duration limits',np.round(3600*np.array([[.335,.345],[.0915,.0925]]),2))
assert 109>=min(bounds[:,:3].sum(1))-3197>79
assert 109<=max(bounds[:,:3].sum(1))-3197
assert bounds[2,3]<1223 and bounds[2,4]<353.9
dur=time(d+rng.uniform(-1,1,(N,5))*q,v+rng.uniform(-.5,.5,(N,5))+rng.uniform(-.5,.5,(N,5)))
def compatible(t):
 return np.all((bounds[0]-1e-8<=t)&(t<=bounds[2]+1e-8),axis=1)
assert compatible(dur).all()
shift=dur[:,[1,2,3,4,0]];assert not compatible(shift).any()
t3=dur[:,:3].sum(1)-3197
print('end segment 3 closer to DST, ordered, shuffled, clock shifted out',sum(abs(t3-109)<abs(t3-79)),sum(compatible(dur)),sum(compatible(shift)),sum(compatible(dur+[0,0,30,0,0])))
assert not compatible(dur+[0,0,30,0,0]).any()
for tau in [1253,1223,353.90]:
 k=3 if tau>1000 else 4
 print('dt, implied GS, TAS, implied distance at printed speed, distance excess',tau,round(d[k]*3600/tau,3),round(d[k]*3600/tau-w[k],3),round(v[k]*tau/3600,3),round(v[k]*tau/3600-d[k],3))
civil=(99.183389,5.582566);last=(96.3423,6.5770)
azi,_,m=G.inv(*civil,*last)
print('civilian proxy to provisional last vector',round(azi%360,2),round(m/1852,3),round(m/1852*3600/1281,3))
for t in [28,58]:
 sp=rng.uniform(480,540,N);theta=rng.uniform(275,305,N)
 x,y,_=G.fwd(*[np.full(N,f) for f in civil],theta,sp*t*1852/3600)
 ell=G.inv(x,y,*[np.full(N,f) for f in last])[2]/1852
 print('civil proxy advanced',t,'s, sampled NM, min extra position error needed NM',np.round([min(ell),max(ell),min(abs(ell-173.5))],3))
 err=G.fwd(*[np.full(N,f) for f in last],rng.uniform(0,360,N),rng.uniform(0,5*1852,N))
 delta=G.inv(x,y,err[0],err[1])[2]/1852
 print('5 NM displacement examples bracketing 173.5',np.round([min(delta),max(delta)],3))
 assert min(delta)<173.5<max(delta)
