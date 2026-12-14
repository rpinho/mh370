import numpy as np
rng=np.random.default_rng(655)
for trueangle in (0,58,118):
 q=np.exp(2j*np.deg2rad(trueangle))
 samples=rng.uniform(-9,9,(4096,24))
 aa=q*np.exp(2j*np.deg2rad(samples))
 bb=aa* rng.uniform(.1,1,aa.shape)
 mean=np.angle(bb.mean(1),deg=True)/2
 assert (abs((mean-trueangle+90)%180-90)<9).all()
 a=(mean-trueangle+90)%180-90
 assert not (abs((a+90+90)%180-90)<9).any()
def check(x):
 m=x.mean(1)
 k=np.angle(m)[:,None]
 return (np.abs(np.angle(x*np.exp(-1j*k)))<np.deg2rad(40)).sum(1)>=12
noise=np.exp(2j*rng.uniform(0,np.pi,(4096,24)))
print('24 random uniform patch directions within 20 degrees of their estimated mean, passing half of 24',sum(check(noise)))
for mode in ['noise','bright','dark']:
 n=0
 for _ in range(32):
  z=rng.normal(0,10,(128,48,64));k=rng.integers(10,55,(128,1,1))
  x=z+{'noise':0,'bright':40,'dark':-40}[mode]*(np.arange(64)>=k)
  i=np.abs(np.diff(x,axis=2)).mean(1).argmax(1)+1
  n+=int((i==k.ravel()).sum())
 print('seam peak correct',mode,n)
 if mode=='noise':assert n<120
 else:assert n==4096
