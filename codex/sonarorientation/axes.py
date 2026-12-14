from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,label,map_coordinates
from pyproj import Geod
import json
g=Geod(ellps='WGS84')
src=Path('../darkcontext/context.npz')
if not src.exists():src=Path('../../darkcontext/src/context.npz')
q=np.load(src)
L,T,dx,dy=q['ref'];cx,cy=q['xy']
lon=L+(cx+.5)*dx;lat=T-(cy+.5)*dy
a=g.inv(lon,lat,lon+dx,lat)[2];b=g.inv(lon,lat,lon,lat-dy)[2]
print('metres per pixel',round(a,4),round(b,4))
rng=np.random.default_rng(3904)
def angle(z):return np.angle(z,deg=True)/2%180
def dist(x,y):return np.abs((x-y+90)%180-90)
def unit(z):return z/np.maximum(abs(z),1e-14)
N=96
i,j=np.indices((N,N))
hann=np.outer(np.hanning(N),np.hanning(N))
F=np.fft.fftfreq(N)
c=-F[:,None]/b+1j*F[None,:]/a
def fft(z,lo,hi):
 m=(abs(c)>=1/hi)&(abs(c)<1/lo)
 y=(z-(z*hann).sum((1,2),keepdims=True)/hann.sum())*hann
 w=abs(np.fft.fft2(y)[:,m])**2
 return (w*(-unit(c[m])**2)).sum(1)/np.maximum(w.sum(1),1.e-10)
def grad(z,s):
 u,v=np.gradient(gaussian_filter(z.astype(float),sigma=(0,s/b,s/a)),axis=(1,2))
 h=(-u/b+1j*v/a)
 return -(h**2*hann).sum((1,2))/np.maximum((abs(h)**2*hann).sum((1,2)),1.e-12)
def trials():
 counts=np.zeros((3,2),int)
 for _ in range(64):
  az=rng.uniform(0,180,(64,1,1));t=np.deg2rad(az)
  noise=rng.normal(size=(64,N,N))
  p=np.sin((j*a*np.cos(t)+i*b*np.sin(t))*2*np.pi/rng.uniform(75,135,(64,1,1))+rng.uniform(0,6.28,(64,1,1)))
  x=noise+p*rng.uniform(.6,2,(64,1,1))
  shuffled=np.take_along_axis(x.reshape(64,-1),np.argsort(rng.random((64,N*N)),1),1).reshape(x.shape)
  for h,z in enumerate((x,noise,shuffled)):
   for k,m in enumerate([fft(z,60,160),grad(z,15)]):
    counts[h,k]+=np.sum((abs(m)>.5)&(dist(angle(m),az.ravel())<10))
 assert min(counts[0])>=4050 and max(counts[1:].ravel())<200,counts
 print('planted, noise, shuffle at 10 degrees and 0.5 coherence',counts.tolist())
trials()
px=q['pixels'].astype(float);assert px.shape==(641,641)
for margin in (32,64):
 dirs=[]; valid=[]
 for x0 in range(32,641-32-N+1,N):
  for y0 in range(32,641-32-N+1,N):
   if x0+95<252-margin or x0>473+margin or y0+95<339-margin or y0>418+margin:
    valid.append(px[y0:y0+N,x0:x0+N]);dirs.append((x0,y0))
 assert all(k.shape==(N,N) for k in valid) and all(x+N<=641-32 and y+N<=641-32 for x,y in dirs)
 z=np.array(valid)
 print('margin, blocks',margin,len(z))
 assert len(z)>=12
 for lo,hi,s in [(20,60,5),(60,160,15),(160,350,40)]:
  pairs=[]
  for m in [fft(z,lo,hi),grad(z,s)]:
   axis=angle(m.sum());vote=angle(unit(m).sum())
   support=np.sum(dist(angle(m),axis)<=20)
   print(lo,hi,s,'mean/vote',np.round([axis,vote],2),'mean coherence',round(float(abs(m.mean())),3),'support',int(support))
   pairs.append((axis,support))
  print('stable',bool(dist(*[k[0]for k in pairs])<=10 and min(k[1]for k in pairs)*2>=len(z)))
z=px
def lineangle(t):
 k,_=label(z<t,np.ones((3,3)))
 ids,cnt=np.unique(k[349:371,270:302],return_counts=True)
 r=ids[1+cnt[1:].argmax()]
 y,x=np.where(k==r);x=x*a;y=-y*b
 w,m=np.linalg.eigh(np.cov([y,x]))
 azi=angle((m[0,1]+1j*m[1,1])**2)
 vp=(y*m[0,1]+x*m[1,1])
 up=(-y*m[1,1]+x*m[0,1])
 V=np.r_[np.arange(vp.min()-600,vp.min(),5),np.arange(vp.max(),vp.max()+600,5)]
 def sample(u):
  return map_coordinates(z,[(-V*m[0,1]+u*m[1,1])/b,(V*m[1,1]+u*m[0,1])/a],order=1)
 mid=np.median(up);s=sample(mid);d=sample(mid+80);e=sample(mid-80)
 print('region',t,'pixels',len(x),'axis',round(float(azi),2),'median and dark fraction on extension and at 80m offsets',[(round(float(np.median(q)),1),round(float((q<t).mean()),3))for q in (s,d,e)])
 return azi
axes=[lineangle(k)for k in [100,120,150]]
print('boundary locations',320-(cx%512)+512,320-cy%512)
for idx,arr in [(320-(cx%512)+512,z),(320-cy%512,z.T)]:
 dif=np.abs(np.diff(arr,axis=1))
 mean=dif.mean(axis=0)
 print('boundary',idx,'mean step, median, percentile',np.round([mean[idx-1],np.median(mean),np.mean(mean<=mean[idx-1])],3))
pin=json.loads(Path('p2.geojson').read_text())['features']
print('catalogue',len(pin));assert len(pin)==43
ds=[]
for k in pin:
 p=k['properties'];d=g.inv(lon,lat,*k['geometry']['coordinates'])[2]/1000
 ds.append((round(d,3),p['CONTACT_RE'],p['BLOCK_NO'],p['HEADING_D'],p['ACOUSTIC_S']))
for r in [10,25,50]:
 print('within km',r,sum(x[0]<=r for x in ds))
for d,k,bl,v,src in sorted(ds)[:5]:
 print('near',d,k,bl,v,src,'difference',np.round(dist(np.array(axes),v),2))
nearest=sorted(ds)[0]
assert nearest[1]=='FD0302_ROV' and abs(nearest[0]-13.297)<.001
assert np.allclose(axes,[118.23,118.01,106.15],atol=.01)
print('catalogue axes within 10 degrees of nearest, nonzero',sum(d[3]!=0 and dist(d[3],nearest[3])<=10 for d in ds),sum(d[3]!=0 for d in ds))
