from pathlib import Path
from hashlib import sha256
import numpy as np, csv, itertools as it
from scipy.sparse.csgraph import connected_components
from numpy.lib.stride_tricks import sliding_window_view
root=Path('../powernative')
if not (root/'native.npz').exists():root=Path('../../powernative/src')
for key,code in [('native.npz','adebfec0a1e370fc789a67ee4170aae1be03d087c2ada1c3882e5c0b79471782'),('mapped.csv','a290ce1ff9c24b14537a9b37e8e19ecb0709e104eabf500fd149cc7465faf7e3')]:
 assert sha256((root/key).read_bytes()).hexdigest()==code
# matched filters: nearest grid samples along bar and flanks
def stripe_grid():
 m=[]
 for a,d in it.product(np.arange(6)*np.pi/6,range(-2,3)):
  pts=[]
  for off in [0,-4,4]:
   x=np.repeat(np.arange(-9,10),3)
   y=d+off+np.tile(np.arange(-1,2),19)
   i=np.rint(x*np.cos(a)-y*np.sin(a)).astype(int)+12
   j=np.rint(y*np.cos(a)+x*np.sin(a)).astype(int)+12
   assert min(i.min(),j.min())>=0 and max(i.max(),j.max())<25
   pts.append(i*25+j)
  m.append(pts)
 return np.array(m)
idx=stripe_grid()
def median(z):return np.partition(z,z.shape[-1]//2,axis=-1)[...,z.shape[-1]//2]
def bar(z):
 b=median(z.reshape(len(z),625)[:,idx]).astype(int)
 l=b[:,:,0]-b[:,:,1];r=b[:,:,0]-b[:,:,2]
 return np.maximum(np.minimum(l,r),np.minimum(-l,-r)).max(axis=1)
def extract(z):
 a=sliding_window_view(z,(7,7),axis=(1,2)).reshape(len(z),361,49)
 lo=median(a).min(1);mid=median(z.reshape(len(z),625))
 su=a.sum(2,dtype='i4');sq=(a.astype('i4')**2).sum(2,dtype='i4')
 sd=np.sqrt((sq*49-su*su).min(1))/49
 w=z.astype(float)
 delta=np.hstack([np.abs(np.diff(w,axis=k)).reshape(len(w),-1)for k in [1,2]])
 return np.stack([mid,w.std((1,2)),np.median(delta,axis=1),(z==255).sum((1,2)),sd,lo/mid,bar(z)],axis=1)
def flags(v):
 return np.stack([v[...,3]>=32,v[...,4]<=1,v[...,5]<=.6,v[...,6]>=30,v[...,6]>=15,v[...,6]>=45],axis=-1)
gen=np.random.default_rng(62254)
N=4096
def summary(z):
 v=np.vstack([extract(h) for h in np.array_split(z,32)])
 return flags(v).sum(0)
def shuffle(z):
 return gen.permuted(z.reshape(N,-1),axis=1).reshape(z.shape)
def plant(z):
 s=gen.integers(0,len(idx),N)
 o=z.copy().reshape(N,625)
 o[np.arange(N)[:,None],idx[s,0]]=np.where(gen.random((N,1))>.5,60,190)
 return o.reshape(z.shape)
def controls():
 base=np.clip(np.rint(gen.normal(125,8,(N,25,25))),1,255).astype('u1')
 block=base.copy()
 i,j=gen.integers(0,19,(2,N,1,1))
 block[np.arange(N)[:,None,None],i+np.arange(7)[None,:,None],j+np.arange(7)[None,None,:]]=50
 bars=plant(base)
 clip=base.copy();clip[:,:4,:8]=255
 for title,z in [('noise',base),('block',block),('scrambled_block',shuffle(block)),('clip',clip),('bar',bars),('scrambled_bar',shuffle(bars))]:
  counts=summary(z);print(title,counts)
  if title=='noise':assert not counts.any()
  if title=='block':assert counts[1]==counts[2]==N
  if title=='clip':assert counts[0]==N
  if title=='bar':assert counts[3]==N
  if title.startswith('scrambled'):assert not counts[1:4].any()
controls()
def actual():
 a=np.load(root/'native.npz')
 pixels=a['pixels']
 xy=a['xy'].astype(int)
 off=np.array([(0,0)]+[u for u in it.product([-32,0,32],repeat=2)if u!=(0,0)])
 cut=np.stack([pixels[:,y+38:y+63,x+38:x+63]for x,y in off],axis=1)
 c=cut.reshape(-1,25,25);b=np.vstack([extract(h)for h in np.array_split(c,9)])
 # independent direct median, sd and stripe check
 for chunk,v in zip(np.array_split(c,27),np.array_split(b,27)):
  q=sliding_window_view(chunk,(7,7),axis=(1,2))
  np.testing.assert_allclose(v[:,4],q.std(axis=(-1,-2)).min((1,2)),atol=1e-8)
  np.testing.assert_allclose(v[:,5],np.median(q,axis=(-1,-2)).min((1,2))/np.median(chunk,axis=(1,2)),atol=1e-8)
  vals=np.sort(chunk.reshape(len(chunk),-1)[:,idx],axis=-1)[:,:,:,28].astype(float)
  diff=np.diff(vals[:,:,[1,0,2]],axis=-1)
  np.testing.assert_array_equal(v[:,6],np.max(np.where(diff.prod(axis=-1)<0,np.min(abs(diff),axis=-1),0),axis=1))
 v=b.reshape(105,9,-1);h=flags(v)
 pos=xy[:,None,:]+off[None,:,:]
 mode=np.array([r['mode'] for r in csv.DictReader(open(root/'mapped.csv'))])
 def overlap(p,width):
  z=p[:,None,:]-p[None,:,:]
  x=(np.max(abs(z),axis=2)<width)
  return connected_components(x,directed=False)
 for m in ['all','recover','left','right']:
  mask=np.ones(105,bool)if m=='all' else mode==m
  print(m,len(xy[mask]),'groups 101,25 center,25 all',overlap(xy[mask],101)[0],overlap(xy[mask],25)[0],overlap(pos[mask].reshape(-1,2),25)[0])
  print('flags',h[mask,0].sum(0),h[mask,1:].sum((0,1)))
 print('center minimum',v[:,0].min(0).round(3))
 print('center median',np.median(v[:,0],axis=0).round(3))
 print('center maximum',v[:,0].max(0).round(3))
 print('control median',np.median(v[:,1:],axis=(0,1)).round(3))
 print('control min',v[:,1:].min((0,1)).round(3))
 for group in [np.arange(105),overlap(xy,101)[1]]:
  j=gen.integers(0,9,(N,max(group)+1))[:,group]
  null=h[np.arange(105)[None,:],j].sum(1)
  print('matched shifts central or greater',np.sum(null>=h[:,0].sum(0),axis=0))
  for k,sign in [(1,-1),(2,-1),(4,-1),(5,-1),(6,1)]:
   yy=v[:,:,k]*sign
   print(k,'mean metric as adverse',np.sum(yy[np.arange(105)[None,:],j].sum(1)>=yy[:,0].sum()))
 with open('checks.csv','w')as f:
  w=csv.writer(f);w.writerow('row mode group offset_x offset_y center_value median sd madj saturated min_sd min_ratio stripe'.split())
  group=overlap(xy,101)[1]
  for n in range(105):
   for j in range(9):w.writerow([n,mode[n],group[n],*off[j],cut[n,j,12,12],*v[n,j].round(6)])
 return cut
cut=actual()
v=cut[:,1:].reshape(-1,25,25)
pick=gen.integers(len(v),size=N)
k=gen.integers(len(idx),size=N)
for off in [0,4]:
 for contrast in [20,60]:
  key=k//5*5+(k%5 if off==0 else 4)
  q=idx[key,0];r=q//25;c=q%25
  g=np.deg2rad((key//5)*30)
  i=r+np.rint(-off*np.sin(g))[:,None].astype(int)
  j=c+np.rint(off*np.cos(g))[:,None].astype(int)
  good=(i>=0)&(i<25)&(j>=0)&(j<25)
  fake=v[pick].copy().astype(int).reshape(N,625)
  u,w=np.where(good)
  fake[u,i[u,w]*25+j[u,w]]=np.maximum(1,fake[u,i[u,w]*25+j[u,w]]-contrast)
  best=np.concatenate([bar(z) for z in np.array_split(fake.reshape(N,25,25),32)])
  print('dark bars planted on control data, offset beyond baseline, contrast, hits',off,contrast,int((best>=30).sum()))
