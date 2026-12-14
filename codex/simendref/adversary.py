from sector import *
from scipy.interpolate import CubicHermiteSpline
import zlib
def independent(x,y,h,w,t,ep):
 a=np.deg2rad(x);b=np.deg2rad(y)
 E=np.stack([-np.sin(a),np.cos(a),0*a],1)
 N=np.stack([-np.cos(a)*np.sin(b),-np.sin(a)*np.sin(b),np.cos(b)],1)
 K=np.cross(E,N)
 A=6378137.;e2=1-(1-1/298.257223563)**2
 B=A/np.sqrt(1-e2*np.sin(b)**2)
 O=K*B[:,None];O[:,2]*=1-e2
 L=O+K*h[:,None]
 uvw=E*w[:,:1]+N*w[:,1:2]
 date=-30.584+t*delay
 a=np.array([[18177500.,38051700.,440000.],[18178400.,38050800.,390500.]])
 v=np.array([[1.6,-1.51,-81.88],[1.5,-1.58,-83.21]])
 if ep=='hermite':
  spl=CubicHermiteSpline([-600,0],a,v)
  sat=spl(date);sv=spl(date,1)
 else:sat=a[1]+date*v[1];sv=v[1]
 bto=2.e6*(norm(sat-L)+norm(sat-ground))/299792458.-495679
 bfo=112+uplink*(inner(uvw+K*w[:,2:]-sv,unit(sat-L))-inner(uvw,unit(ideal-O)))-dn*inner(sv,unit(sat-ground))
 return bto,bfo
def run():
 rng=np.random.default_rng(11041)
 # Absolute upper bound on span between bursts for realistic coordinate errors:
 # same interpolation-cell Bernstein controls; include displacement warps and height independently
 maxsep=0;rad=0;results=[]
 for k,p in data():
  for m in ['s1','s2','s4','pch','cub']:
   t,v0,v1,q0,q1=interval(p,m)
   gap=np.max(norm(q0-q1))
   maxsep=max(maxsep,gap)
   assert gap<4100
   for ep in ('linear','hermite'):
    keep=gate(v0,v1,ep,235000,m)[1]
    if keep.any():
     d=max(norm(q0[keep,:,:2]-p[-1,:2]).max(),norm(q1[keep,:,:2]-p[-1,:2]).max())
     rad=max(rad,d)
     results.append(gap+.02*d+26)
 print('maximum pair displacement',round(maxsep,5),'retained distance',round(rad,5),'under distortion',round(max(results),5))
 assert max(results)<4200
 print('corners WGS84',np.round([g.inv(*target,float(r['lon']),float(r['lat']))[-1]for r in csv.DictReader(open('rectangle.csv'))],2))
 for ep in ('linear','hermite'):
  rejects=0;count=0;worst=0
  for k,m in [(5,'s1'),(4,'s4'),(10,'s2'),(5,'cub')]:
   p=dict(data())[k];stored=screen(k,p,m,ep)
   for sign,shift in [(1,500),(-1,-500)]:
    n=512;idx=rng.choice(len(stored[0]),n)
    u=[a[idx]for a in stored];T=u[0]
    ans=evaluate(k,p,m,ep,u,shift,sign,10000,True,synthetic=True)
    j=rng.integers(0,180,n);ang=j*2+rng.uniform(-1,1,n)
    dt=T[:,0]+rng.random(n)*(T[:,2]-T[:,0]);yaw=rng.uniform(-.5,.5,n)
    lon,lat,_=g.fwd(np.full(n,target[0]),np.full(n,target[1]),rng.uniform(-180,180,n),rng.uniform(0,10800,n))
    F,V,_,_=curve(p,m);window=int(m[1])if m.startswith('s')else np.inf
    for i in [0,1]:
     q=F(dt+delay*i);v=V(dt+delay*i)
     q[:,:2]-=p[-1,:2]
     q[:,:2]*=1+rng.uniform(-.01,.01,(n,1));q[:,:2]+=rng.uniform(-8,8,(n,2))
     q[:,2]+=shift+rng.uniform(-1,1,n)
     x,y,_=g.fwd(lon,lat,ang+np.rad2deg(np.arctan2(sign*q[:,0],q[:,1])),norm(q[:,:2]))
     v+=rng.uniform(-1,1,v.shape)*np.array([4,4,.3048])/window
     h=np.radians(ang+yaw)+np.arctan2(sign*v[:,0],v[:,1])
     w=np.column_stack([norm(v[:,:2])*np.sin(h),norm(v[:,:2])*np.cos(h),v[:,2]])
     b,f=independent(x,y,q[:,2],w,i,ep)
     P,H,U=terms(x,y,q[:,2],i,ep)
     assert max(abs(P-b))<1.e-5 and max(abs(f-H-inner(U,w)))<1.e-6
     high,low,top=[z[np.arange(n),j]for z in ans[i]]
     assert np.all((b<=high)&(f>=low)&(f<=top))
     alt=f[::-1];rejects+=sum((alt<low)|(alt>top));count+=n
     worst=max(worst,max(abs(2*f-low-top)/(top-low)))
  print(ep,'4096 paired angular enclosures',count,'shuffled individual rejected',rejects,'max excursion ratio',round(worst,5))
  assert rejects>6000
def positive():
 p=dict(data())[4]
 # Direct check of one radio-only witness at A, one scale, -500 m bias
 ep='hermite';theta=292.7811426;t=414.4462983;az=145.0333965
 result=resolve(p,np.array([t]),'s2',np.array([theta]),ep,10550.,az,-500,-1)
 from witness import margins
 a=margins(result,'A','weak')
 print('radio witness, f,bto',result[:,1,0],result[:,0,0],a[0],a[1])
 assert a[0]<0 and a[1]<0
 with np.load('tiles.npz')as q:
  for offset in (300,550):
   x,y,_=g.fwd(*target,az,offset)
   l,T,dx,dy,w,h=q['ref'][1];i=int((T-y)/dy);j=int((x-l)/dx);k=i//512*int((w+511)//512)+j//512
   tile=np.frombuffer(zlib.decompress(q[f't1_{k}'].tobytes()[4:-4]),'u1').reshape(512,512)
   print('native witness',offset,i,j,tile[i%512,j%512])
   assert tile[i%512,j%512]==0
 print('final height if physical shift',p[-1,2]-500)
if __name__=='__main__':run();positive()
