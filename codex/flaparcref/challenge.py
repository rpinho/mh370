import numpy as np
from core import *
from referee import timing
rng=np.random.default_rng(18400)
n=8192
lats=rng.uniform(-40,-25,n)
hs=rng.uniform(0,12,n)
ts=rng.uniform(0,600,n)
lons=rng.uniform(74,115,n)
meas=timing(lons,lats,hs*1000.,ts+600)
rec=np.array([solve(lat,h,sat(t),dt)for lat,h,t,dt in zip(lats,hs,ts,meas)])
assert max(abs(rec-lons))<1e-10
# Cyclic shift of measured timing paired with independent known positions
shuffled=timing(lons,lats,hs*1000.,ts+600)-np.roll(meas,19)
assert min(abs(shuffled))>1e-6
# Both branches satisfy range. Only eastern root is relevant.
west=np.array([solve(lat,h,sat(t),dt,branch=-1)for lat,h,t,dt in zip(lats,hs,ts,meas)])
assert np.all(west<64.5)and max(abs(timing(west,lats,hs*1000.,ts+600)-meas))<1e-6
# Impossible shell (1 km) or negative distance rejects. Wrong conventions must fail injected range.
for bto in (-550000,-495679+2*(m.dist(G,sat())+1)/C):
 try:solve(-35,10,timing=bto)
 except ValueError:pass
 else:raise AssertionError
for bad in [23000,49660,49660-3*7820,49660-5*7820,18400+8566]:
 try:x=solve(-35,10,timing=bad)
 except ValueError:continue
 assert abs(x-solve(-35,10))>1
print('Known-position injections',n,'max recovery deg',max(abs(rec-lons)),'scrambled controls',n,'min mismatch us',min(abs(shuffled)))
# Position rounding sensitivity. Assume independent-component rounding to nearest published last digit, never a probability model.
def sample(t):
 u=t/600
 span=50+600*u*(1-u)*.005 # metres per satellite component
 # triangle bound on two-leg sum, including GES rounding
 bound=(2*span+50)*m.sqrt(3)
 g=np.array(G)
 s=np.array(sat(t))
 lon=[solve(lat,h,sat(t),R1 if t==T1 else R2)for lat,h in zip(lats,hs)]
 a=np.array([point(lat,x,h)for lat,x,h in zip(lats,lon,hs)])
 def dist(x):return np.linalg.norm(x,axis=-1)
 def path(x,y):return dist(x-y)+dist(x-a)
 ds=rng.uniform(-span,span,a.shape)*.001
 dg=rng.uniform(-.05,.05,a.shape)
 err=abs(path(s+ds,g+dg)-path(s,g))*1000
 assert max(err)<bound
 print('Rounding stress',n,'time',t,'max path m',max(err),'bound m',bound,'timing us',bound/1000*2/C)
sample(T1);sample(T2)
# For every point in the requested band, prove a lower bound conditional on
# exact pulses. Convexity gives D(P1,S2) >= D(P1,S1) + u·(S2-S1).
# Absolute dot product bounded by horizontal displacement plus z displacement times |u_z|.
s,t=sat(T1),sat(T2)
dz=abs(t[2]-s[2])
zbound=(A/m.sqrt(1-E)+12)*m.sin(m.radians(40))+abs(s[2])
satgain=m.dist(s[:2],t[:2])+dz*zbound/slant()
lower=slant()-slant(t,R2)-satgain
print('All-band lower bound exact nominal readings km,km/h',lower,lower*3600/(T2-T1))
assert lower>2.8
for lat,h in zip(lats,hs):
 x=solve(lat,h)
 d=m.dist(point(lat,x,h),t)
 assert d-slant(t,R2)>=lower
print('Clock-alternative exact ack at 35 S, 10 km km/h bound',abs(slant(t,49660-4*7812.5)-m.dist(point(-35,solve(-35,10),10),t))*3600/(T2-T1))
