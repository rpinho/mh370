from scan import *
from scipy.signal import convolve
def independent(q):
 # Input shape N x 301, flat windows. Discrete gaussian weights sampled independently.
 def gauss(q,s):
  r=round(4*s);w=np.exp(-.5*(np.arange(-r,r+1)/s)**2);w/=sum(w)
  return convolve(q,w[None,:],mode='same')
 z=gauss(q,1.5)
 low=gauss(z,10)
 step=np.roll(z,-2,axis=-1)-np.roll(z,2,axis=-1)
 value=np.maximum(abs(z-low),abs(step))
 idx=np.array([75,224]);scan=idx[:,None]+np.arange(-12,13)[None,:]
 a=value[:,scan]
 loc=np.argmax(a,axis=-1)+idx-12
 out=[np.max(a,axis=-1),step[np.arange(len(loc))[:,None],loc],step[:,idx]]
 return np.stack(out,axis=1)
def distribution(q):
 # q equals number of centers x two sides x 301
 med=np.median(q,axis=-1)
 lower,upper=np.percentile(q,[5,95],axis=-1)
 mad=np.median(abs(q-med[...,None]),axis=-1)
 return np.stack((upper-lower,mad),axis=-1)
def tiles_test(u,v):
 x,y=xy(u,v);i,j=ij(x,y)
 return np.minimum(np.minimum(i%512,511-i%512),np.minimum(j%512,511-j%512))*5
def terrain(u,v):
 d=np.load('depth.npz');grid=d['Z'];X=d['X'];Y=d['Y']
 a,b=np.meshgrid(np.arange(-400,401,100),np.arange(-600,601,100))
 x,y=xy(u[:,None]+a.ravel(),v[:,None]+b.ravel())
 px,py=Transformer.from_crs(4326,3857,always_xy=True).transform(x,y)
 i=np.rint((Y[0]-py)/150).astype(int);j=np.rint((px-X[0])/150).astype(int)
 d=grid[i,j]
 return np.ptp(d,axis=1)
def checks():
 rng=np.random.default_rng(218);r=np.arange(-750,751,5)
 control=rng.normal(100,2,(4096,len(r)))
 fig=control+42*((r>=-375)&(r<370))
 assert independent(control)[:,0].max()<9
 assert independent(fig)[:,0].min()>24
 # Regression test for excluding zero windows
 patch=np.ones((920,1000),'u1')
 patch[121,311]=0;patch[690,617]=0
 I=np.arange(200,720,4);J=np.arange(200,800,5)
 expect=occupied(patch,I,J)
 for k in range(4096):
  i=int(rng.integers(len(I)));j=int(rng.integers(len(J)))
  assert bool(expect[i,j])==np.any(patch[I[i]-180:I[i]+181,J[j]-150:J[j]+151]==0)
 print('independent 4096 Gaussian responses and 4096 injected omission masks verified')
def run():
 checks()
 u,v,m=grid()
 i,j,U,V,good=obtain(u,v,m,0)
 d=dict(np.load('candidates.npz'))
 assert np.array_equal(U[good],d['u'])and np.array_equal(V[good],d['v'])
 p=d['a'];ref=d['ref'];hit=qmatch(p,ref)[0][:,0]
 ins=np.flatnonzero(hit);rng=np.random.default_rng(251)
 samp=rng.choice(len(p),4096,replace=False)
 allidx=np.r_[ins,samp]
 at=np.r_[0,d['u'][allidx]];ac=np.r_[0,d['v'][allidx]]
 f=np.vstack([ref[None],p[allidx]])
 # Independent scalar extraction
 z=np.empty((len(f),2,301))
 for k,(a,b) in enumerate(zip(at,ac)):
  i0=len(v)//2+b//5;j0=len(u)//2+a//5
  if k:assert m[i0-180:i0+181,j0-150:j0+151].min()>0
  for w,side in enumerate([-1,1]):
   strip=m[i0+side*np.arange(133,178),j0-150:j0+151]
   z[k,w]=strip.sum(axis=0)/45
 alt=np.concatenate([independent(row)for row in z.transpose(1,0,2)],axis=2)
 err=np.max(abs(alt-f[:,:3,:]))
 print('cross-score discrepancy',round(err,9))
 assert err<1.e-7
 vals=distribution(z);print('profile Q90 & MAD',vals[0].round(3))
 for label,t in [('primary',slice(1,1+len(ins))),('random',slice(-len(samp),None))]:
  b=alt[t];same=b[:,0,:]>=ref[0]
  print(label,'all components >= count',np.sum(same.all(1)),'same sign local',np.sum((np.sign(b[:,1])==np.sign(ref[1])).all(1)))
  for factor in [1.5,2,3]:
   okay=(vals[t]<=factor*vals[0]).all((1,2));print(label,factor,'matched',sum(okay),'of',len(okay))
 # evaluate robust rule on all without duplicating peak extraction
 match=[]
 for vi in i:
  z=np.stack([profile(m,vi,side)[j[:,None]+np.arange(-150,151)]for side in [-1,1]],1)
  vals0=distribution(z)
  match.append(np.all(vals0<=2*vals[0],axis=(1,2)))
 allok=np.stack(match)[good]
 print('all controls matched',allok.sum(),'hits',sum(allok&hit))
 # proximity of four matched offsets to TIFF boundaries
 near=np.stack([tiles_test(at+du,ac+dv)for du in (-375,370)for dv in (-775,775)],1)
 dem=terrain(at,ac)
 for label,s in [('target',slice(0,1)),('primary',slice(1,1+len(ins))),('random',slice(-len(samp),None))]:
  print(label,'boundary within 25m at 0..4 corners',np.bincount((near[s]<=25).sum(1),minlength=5),'depth relief stats',np.nanpercentile(dem[s],[0,5,50,95,100]).round(2),'n good',np.isfinite(dem[s]).sum())
 save('differences',[[a,b,int(k>0),round(dd,3),*e,*o.ravel().round(3)]for k,(a,b,e,dd,o)in enumerate(zip(at,ac,near,dem,vals))][:1+len(ins)],'u v control relief near1 near2 near3 near4 nw_span nw_mad se_span se_mad')
if __name__=='__main__':run()
