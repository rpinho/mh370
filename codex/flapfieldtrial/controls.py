from estimates import *
import numpy as np
import scipy.ndimage as ndi
movieframes=movie()
# Transit consistency only over common active intervals.
metres=scale(movieframes[0])[2]
p=extract(movieframes)
t=np.arange(16)*150.
ref=diagnostics(p,t,metres)
for th in [35,45,50,60,70,80,90]:
 v=diagnostics(extract(movieframes,th),t,metres)
 assert abs(v[3]-ref[3])<.1 and abs(v[2]-ref[2])<.0001
# Independent geometry via pooled thresholded pixels (no individual drifter IDs)
def alternate(a):
 rr,gg,bb=a[55:558,351:690].astype(int).transpose(2,0,1)
 masks=[(rr>137)&(bb>137)&(gg<120),(bb>141)&(rr<115)&(gg<115),(rr>141)&(gg<115)&(bb<115)]
 pts=[]
 for m in masks:
  rows,cols=np.where(m)
  pts.append([cols.mean()+351,rows.mean()+55])
 return pts
aa=np.array([alternate(q)for q in movieframes[2:18]])
a=np.concatenate([aa,p[:,-1:]],axis=1)
alt=diagnostics(a,t,metres)
print('Pooled-color estimate (biased under occlusion)',alt,'vs',ref)
# Endpoint cross-check using rounded, visually reviewed marker centres and equal 2.035m/pixel.
# Red western pair on frame 17 represented by the centre of the merged marker.
first=np.array([[549,144],np.mean([[469,174],[496,194],[548,215]],axis=0),np.mean([[481,134],[505,157],[540,171]],axis=0)])
last=np.array([[415,507],np.mean([[459,338],[508,349],[570,374]],axis=0),np.mean([[384,379],[384,379],[449,414]],axis=0)])
v=(last-first)*[2.035,-2.035]/2250;f,b=v[0]-v[1],v[2]-v[1]
meas=np.linalg.norm(f)-np.linalg.norm(b)
print('Independent endpoint speed and angle',meas,offset(b,f))
assert abs(meas-ref[2])<.003 and abs(offset(b,f)-ref[3])<1.5
def checkplot():
 rows=list(csv.DictReader(open('plot.csv')));assert len(rows)==13
 for row,idx in zip(rows[6:8],[slice(0,8),slice(8,16)]):
  obs=diagnostics(p[idx],t[idx],metres)
  assert abs(obs[0]-float(row['speed_m_s']))<.003
  assert abs(obs[3]-float(row['left_of_undrogued_deg']))<1
  assert abs(obs[4]-float(row['left_of_wind_deg']))<5
checkplot()
# Monte Carlo perturbations indicate extraction sensitivity only.
rng=np.random.default_rng(20170208)
pt=p[None]+rng.uniform(-1,1,(4096,)+p.shape)
vel=np.einsum('ijkl,j->ikl',pt,t-t.mean())/np.sum((t-t.mean())**2)*metres
F=vel[:,0]-vel[:,1];B=vel[:,2]-vel[:,1]
res=np.stack([np.linalg.norm(F,axis=1)-np.linalg.norm(B,axis=1),offset(B,F)],axis=1)
print('Uniform ±1 px digitization stress percentiles 2.5/50/97.5',np.percentile(res,[2.5,50,97.5],axis=0))
# Artificial parametric time tracks, with shared unknown current, arbitrary orientation,
# direct positive and negative increments, left/right signs, rounding and time permutations.
n=8192
b=rng.uniform(.08,.16,n);e=rng.uniform(.06,.12,n)*rng.choice([-1,1],n,p=[.25,.75])
e=np.where(e<0,-.04,e)
base=rng.uniform(-np.pi,np.pi,n);angle=rng.choice([-1,1],n)*rng.uniform(12,36,n)
def vec(a,m):return np.column_stack([np.cos(a)*m,np.sin(a)*m])
truth=np.stack([vec(base+np.deg2rad(angle),b+e),np.zeros((n,2)),vec(base,b)],axis=1)
current=rng.uniform(-.4,.4,(n,1,2))
start=rng.uniform(100,500,(n,3,2))
z=np.rint(start[:,None]+t[None,:,None,None]*(truth+current)[:,None]/metres)
def calc(z):
 v=np.einsum('ijkl,j->ikl',z,t-t.mean())/np.sum((t-t.mean())**2)*metres
 return v-v[:,1:2]
dv=calc(z)
s=np.linalg.norm(dv[:,0],axis=1)-np.linalg.norm(dv[:,2],axis=1)
o=offset(dv[:,2],dv[:,0])
assert np.all(np.sign(s)==np.sign(e))and np.all(np.sign(o)==np.sign(angle))
assert max(abs(o-angle))<3 and max(abs(s-e))<.003
perm=np.take_along_axis(z,np.argsort(rng.random((n,len(t))),axis=1)[:,:,None,None],axis=1)
noise=calc(perm)
passed=(np.linalg.norm(noise[:,0]-truth[:,0],axis=1)<.003)&(np.linalg.norm(noise[:,2]-truth[:,2],axis=1)<.003)
print('Injections',n,'worst m/s',max(abs(s-e)),'worst degrees',max(abs(o-angle)),'scrambles accepted',int(passed.sum()))
assert not passed.any()
# Inject high-contrast coloured dots into a neutral patch for a centroid test, cross-text and cyan rejection.
# Patches are shifted into the locator's active box to keep runtime bounded.
count=0
yy,xx=np.indices((24,24))
for i in range(2048):
 img=np.full((68,376,3),255,dtype=np.uint8)
 x,y=rng.uniform(5,18,2)
 inside=(xx-x)**2+(yy-y)**2<3.7**2
 img[44:,352:][inside]=[245,15,245]
 out=locate(img)
 assert len(out['mag'])==1 and not out['red']and not out['blue']
 assert np.linalg.norm(np.array(out['mag'][0][:2])-[x+352,y+44])<.36
 img[44:,352:][inside]=[0,245,245]
 out=locate(img)
 assert not out['mag']and not out['red']and not out['blue']
 count+=1
print('Centroid and cyan exclusion controls',count)
