import sys,zipfile,csv
sys.path.insert(0,'../../markradio15/src')
from fields import *
E=['hermite','linear']
T=np.array([303.5,311.527])
with zipfile.ZipFile('../../markradio15/src/boeing.zip')as z:
 p=np.loadtxt(z.open('Case 04.csv'),delimiter=',',skiprows=1)[:,1:]*[1852.,1852.,.3048]
end=np.loadtxt('../../markaltcontinue/src/trajectory.csv',delimiter=',',skiprows=1)[-1,1:3]
poly=PchipInterpolator(np.arange(len(p)),p)
orig=rotate(poly(T)-np.r_[p[-1,:2]+end,0],145);vorig=rotate(poly(T,1),145)
pose=orig.copy();vel=vorig.copy()
w=np.loadtxt('../../markaltjoint/src/broad_0_6.csv',delimiter=',',skiprows=1)
idx=np.searchsorted(w[:,0],T)
assert (w[idx,0]==T).all()
pose[:,2]=w[idx,1];vel[:,2]=w[idx,2]
def forward(x,y,i,q):
 n=len(x)
 return g.fwd(x,y,np.full(n,np.degrees(np.arctan2(*q[i,:2]))),np.full(n,norm(q[i,:2])))[:2]
def first(x,y,q):
 u,v=forward(x,y,0,q)
 return terms(u,v,np.full_like(x,q[0,2]),0,'hermite')[0]
def root(y,b,q):
 lo=np.full_like(y,70.);hi=lo+42
 assert (first(lo,y,q)<b).all() and (first(hi,y,q)>b).all()
 a=lo;c=hi
 for j in range(10):
  fa=first(a,y,q)-b;fc=first(c,y,q)-b
  if np.max(abs(fc))<1e-6:break
  a,c=c,c-fc*(c-a)/np.where(abs(fc)<1e-7,1.,fc-fa)
 for j in range(43):
  mid=(lo+hi)/2;mask=first(mid,y,q)<b
  lo=np.where(mask,mid,lo);hi=np.where(mask,hi,mid)
 assert np.max(abs(first(mid,y,q)-b))<1e-5 and np.max(abs(mid-c))<1e-7
 return mid
def direct(x,y,q,v,ep):
 res=[]
 for j in range(2):
  lon,lat=np.deg2rad(forward(x,y,j,q))
  N=6378137/np.sqrt(1-.0066943799901413165*np.sin(lat)**2)
  up=np.stack([np.cos(lon)*np.cos(lat),np.sin(lon)*np.cos(lat),np.sin(lat)],-1)
  east=np.stack([-np.sin(lon),np.cos(lon),lon*0],-1)
  north=np.cross(up,east)
  P=N[:,None]*up;P[:,2]*=1-.0066943799901413165
  S,V=state(-30.584+j*8.027,ep)
  diff=S-P-up*q[j,2]
  horizontal=east*v[j,0]+north*v[j,1]
  F=112+uplink*(inner(unit(diff),horizontal+up*v[j,2]-V)-inner(unit(ideal-P),horizontal))-dn*inner(V,unit(S-ground))
  B=(norm(diff)+norm(S-ground))*2e6/C-495679
  res.append([B,F])
 return np.array(res).transpose(1,2,0)
def readout(x,y,q=pose,v=vel):
 both=[]
 for ep in E:
  a=exact(x,y,np.tile(q,(len(x),1,1)),np.tile(v,(len(x),1,1)),ep)
  assert np.max(abs(a-direct(x,y,q,v,ep)))<1e-6
  both.append(a)
 return np.stack(both,axis=2)
def gate(b):
 r=margins(b)
 d=b[...,None,:]-cent
 z=(d/sigma**2).sum(-1)/np.sqrt((1/sigma**2).sum(-1))
 assert np.max(abs(z-r[...,2]))<1e-8
 return abs(r).max((-1,-2,-3))
def freqpass(err):return (err.min((-1,-2))>=-28)&(err.max((-1,-2))<=18)
def controls():
 rng=np.random.default_rng(524548);n=4096
 x=rng.uniform(82,101,n);y=rng.uniform(-40,-31,n)
 b,f=readout(x,y)
 a=root(y,b[:,0,0],pose)
 assert np.max(abs(x-a))<1e-7
 # Synthetic measurements centered on the model, known random measurement errors
 base=rng.uniform(-10,10,(n,1,2))+[18400,18387]
 noise=rng.uniform(-24,15,(n,1,2));bias=[77.1353163,71.1353163]
 measured=f[:,:1]+bias+noise
 expect=f+bias
 good=gate(b-b[:,:1]+base)
 reject=gate(b-b[rng.permutation(n),:1]+base)>1
 far=gate(b-b[:,:1]+base+[0,170])>1
 rev=freqpass(measured[...,::-1]-expect)
 cand=freqpass(measured-expect)
 print(n,'location recoveries, timing pass',sum(good<=1),'frequency pass',sum(cand),'swapped timing rejects',sum(reject),'disjoint rejects',sum(far),'reversal rejects',sum(~rev))
 assert (good<=1).all() and cand.all() and far.all() and reject.mean()>=.95 and not rev.any()
 for angle in [90.,270.]:
  xx,yy,_=g.fwd(x,y,np.full(n,angle),np.full(n,30000.))
  off=gate(readout(xx,yy)[0]-b[:,:1]+base)>1
  print('off-arc rejects',angle,sum(off))
  assert off.all()
controls()
x0,y0=92.4070625,-35.8235625
n=2048;y=y0+np.arange(-n,n+1)/512.
delay0=first(np.array([x0]),np.array([y0]),pose)
x=root(y,delay0,pose)
assert abs(x[n]-x0)<1e-8
km=g.inv(np.full_like(x,x0),np.full_like(y,y0),x,y)[2]/1000
print('range km',km[0],km[-1])
with open('scan.csv','w')as h:
 writer=csv.writer(h);writer.writerow(['path','correction_delta','grid_offset','distance_km','max_timing','low_hz','high_hz','pass'])
 for label,q,v in [('fit',pose,vel),('chart',orig,vorig)]:
  b,f=readout(x,y,q,v)
  m=gate(b)
  error=np.array([182.,-2.])-f-[77.1353163,71.1353163]
  print(label,'time max',m.max(),'center',m[n],error[n],'time passes',sum(m<=1))
  if label=='fit':assert max(abs(m[n]-.5492619),abs(error[n].min()+27.95),abs(error[n].max()-17.95))<1e-5
  for delta in [0.,-.1,.1,-1.,1.]:
   e=error-delta
   a=(m<=1)&freqpass(e)
   tight=(m<=1)&(abs(e).max((1,2))<=13)
   i=np.where(a)[0]
   span=g.inv(x[i[0]],y[i[0]],x[i[-1]],y[i[-1]])[2]/1000 if len(i) else None
   runs=np.flatnonzero(np.diff(np.r_[0,a,0]))-n
   print(label,delta,'broad',len(i),'tight',sum(tight),'runs half open',runs,'span',span,'distance >=100,250,500',[sum(a&(km>=j))for j in [100,250,500]])
   for j in range(len(x)):
    writer.writerow([label,delta,j-n,*np.round([km[j],m[j],e[j].min(),e[j].max()],7),int(a[j])])
for az in [90.,270.]:
 xx,yy,_=g.fwd(x,y,np.full_like(y,az),np.full_like(y,30000.))
 print('witness east-west translate',az,sum(gate(readout(xx,yy)[0])<=1))
