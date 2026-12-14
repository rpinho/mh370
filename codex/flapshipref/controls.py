from stress import *
from itertools import product
def independent(axes,grid,q):
 ix=[];weights=[]
 for a,x in zip(axes,q.T):
  i=np.clip(a.searchsorted(x,side='right')-1,0,len(a)-2);ix.append(i)
  w=(x-a[i])/(a[i+1]-a[i]);assert np.all((0<=w)&(w<=1))
  weights.append(w)
 out=np.zeros((len(q),2))
 for mask in product([0,1],repeat=4):
  val=grid[tuple(i+m for i,m in zip(ix,mask))]
  wt=np.prod([w if m else 1-w for m,w in zip(mask,weights)],axis=0)
  out+=val*wt[:,None]
 return out
def run():
 rng=np.random.default_rng(52141);n=8192
 axes,g=model();a,q,o,f,r,v=ship();p=predict(axes,g,q)['primary']
 assert np.allclose(independent(axes,g,q),p,atol=1e-13,equal_nan=True)
 corners=rng.uniform([x[0]for x in axes],[x[-1]for x in axes],(n,4))
 d=independent(axes,g,corners);test=RegularGridInterpolator(axes,g)(corners)
 assert np.allclose(d,test,atol=1e-13,equal_nan=True)
 print('Independent interpolation',len(q),n,np.nanmax(abs(d-test)))
 # Pure time, depth, and space perturbations. Full affine field recovery.
 axes0=[np.linspace(-1,1,4)for _ in range(4)]
 u=rng.normal(size=(4,2));x=rng.uniform(-1,1,(n,4))
 g0=np.stack(np.meshgrid(*axes0,indexing='ij'),axis=-1)@u
 assert np.allclose(independent(axes0,g0,x),x@u,atol=1e-13)
 # Signed bias recovery with random courses, plus randomized orientation nulls.
 az=rng.uniform(-np.pi,np.pi,(n,15))
 dirs=np.stack([np.sin(az),np.cos(az)],axis=2)*rng.uniform(2,7,(n,15,1))
 assert np.allclose(right(np.array([[0.,1.],[1.,0.]])),[[1,0],[0,-1]])
 coefs=rng.uniform(.02,.06,(n,2))*rng.choice([-1,1],size=(n,2))
 err=np.array([transfer(X,c)for X,c in zip(dirs,coefs)])
 recovery=np.array([coeff(X,y)for X,y in zip(dirs,err)])
 null=np.array([coeff(X,y)for X,y in zip(np.roll(dirs,1,axis=0),err)])
 worst=abs(recovery-coefs).max()
 assert worst<1e-12 and np.min(norm(null-coefs))>.001
 print('Bias injections',n,'max',worst,'scramble minimum deviation',np.min(norm(null-coefs)))
 # Mask test. Fills must propagate when any corner is unavailable.
 g0[1,1,1,1]=np.nan
 assert np.isnan(independent(axes0,g0,np.zeros((1,4)))).all()
 assert np.isnan(p).all(axis=1).sum()==19
 # Test consistency of rescaling with a structural endpoint known from the scale definition.
 assert abs(.0003051851*32767-10)<1e-5
 # Time shifts by whole blocks on route retain smoothness but remove colocation.
 h=np.floor(24*q[:,0]).astype(int)
 for code in [0,1]:
  ix=(a['local']==code)&np.isfinite(p).all(axis=1)
  x=block(o[ix],h[ix]);z=block(p[ix],h[ix])
  original=rms(x-z)
  shifts=np.array([rms(x-np.roll(z,i,axis=0))for i in range(1,len(z))])
  print('group',code,'hourly vector rms',original,'cyclic shifts min/median/max',np.percentile(shifts,[0,50,100]),'better',sum(shifts<=original),'of',len(shifts))
  for mask in [[1,1],[-1,1],[1,-1],[-1,-1]]:
   print('model signs',mask,'block rms',rms(x-z*mask),'demeaned',rms((x-mean(x))-(z-mean(z))*mask))
  print('corr E,N',*[np.corrcoef(x[:,i],z[:,i])[0,1]for i in [0,1]])
if __name__=='__main__':run()
