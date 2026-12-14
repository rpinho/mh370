from flight import *
rng=np.random.default_rng(499)
N=4096
# Independent known accelerations by kinematics, with crosswind.
u,v,w,az,acc,wind=rng.uniform([145,0,5,-3,-2,-30],[210,1,75,3,2,30],(N,6)).T
t=np.linspace(0,8,32)
z=np.zeros((len(t),N))
V=np.hypot(u,w)
speed=V+t[:,None]*acc
e0=u/V*np.sin(az);n0=u/V*np.cos(az)
def F(vel):
 return force(vel*e0+wind,vel*n0,vel*w/V,wind,z,z+250,z+450,t)
for a in [1,-1]:
 M,K,n,nmin,cl,dmax,dmin,*_=F(V+a*acc*t[:,None])
 assert np.max(abs(dmax-(w/V-a*acc/g)))<1e-10 and np.max(abs(dmax-dmin))<1e-10
 assert np.max(abs(n-u/V))<1e-10
 assert np.min(abs(dmax-np.roll(w/V-a*acc/g,1)))>1e-10
assert (F(V+12*t[:,None])[6]<0).all()
assert (F(V-10*t[:,None])[5]>.5).all()
print('4096 exact projected force controls per sign, shuffled, accelerating and decelerating controls pass')
# Test ground track sign, continuity and saturation under changing wind.
e,n=velocity(speed,speed*w/V,az,wind,z)
assert np.max(abs(e*np.cos(az)-n*np.sin(az)))<1e-10
assert np.max(abs(np.hypot(np.hypot(e-wind,n),speed*w/V)-speed))<1e-9
for k in np.unique(raw['seed']):
 batch=draw(k,1024)
 for duration in (45,75):
  r=fly(batch,Tend=duration)
  s=fly(batch,Tend=duration,steps=100,layers=64)
  err=R.wgs.inv(r[1],r[0],s[1],s[0])[2]
  changes=sum(filters(r)['normal40']!=filters(s)['normal40'])
  print(k,duration,'median/max endpoint m, flips, max peak drag change',np.median(err),err.max(),changes,np.max(abs(r[12]-s[12])))
  assert err.max()<300 and changes<30
# No wind, constant glide ratio reduces to a meridian line with known length.
class Calm:
 def query(self,t,fl,a,b):return np.zeros_like(a),np.zeros_like(a),np.full_like(a,250)
a,b,h,ld=rng.uniform([-37,90,5000,15],[-30,99,11500,19],(N,4)).T
la,lo=glide(Calm(),a,b,h,start,np.zeros_like(a),ld,64)
err=abs(R.wgs.inv(b,a,lo,la)[2]-h*ld)
print('calm meridian error m',np.max(err))
assert np.max(err)<2 and np.all(b==lo)
