import numpy as np
def examine(y):
 assert y.ndim==3 and y.shape[1]==y.shape[2] and y.shape[1]%2
 n=y.shape[1]//2
 missing=(y==0)
 edge=np.maximum.reduce([missing[:,0].any(1),missing[:,-1].any(1),missing[:,:,0].any(1),missing[:,:,-1].any(1)])
 return np.stack([missing[:,n,n],edge,missing.any((1,2)),np.ptp(y,axis=(1,2))==0],axis=1)
def controls():
 rng=np.random.default_rng(3901)
 n=4096
 a=rng.integers(1,256,size=(n,13,13),dtype='u1')
 assert not examine(a).any()
 q=a.copy();q[:,6,6]=0
 assert (examine(q)==[1,0,1,0]).all()
 q=a.copy();q[np.arange(n),rng.choice([0,12],n),rng.integers(13,size=n)]=0
 assert (examine(q)==[0,1,1,0]).all()
 assert (examine(np.ones_like(a))==[0,0,0,1]).all()
 X=rng.integers(10600,90000,size=(n,2));X[:,1]=X[:,0]+rng.integers(-10,11,n)
 offset=X[:,0]//512*512
 W=np.arange(0,1536)+offset[:,None]-512
 k=X//512*512+X%512
 assert (k==X).all()
 assert not ((k+1)==X).any()
 assert not (X==np.roll(k,1,axis=0)).all(1).any()
 for j in range(2):
  assert np.array_equal(W[np.arange(n),X[:,j]-offset+512],k[:,j])
 # Every synthetic sample crosses two tile boundaries.
 base=rng.integers(2,1500,(n,2))*512
 centers=base+rng.integers(-5,6,(n,2))
 grid=np.arange(-6,7)
 rows=centers[:,0,None,None]+grid[None,:,None]
 cols=centers[:,1,None,None]+grid[None,None,:]
 # Encode the exact global sample with block IDs and local offsets.
 blocks=(rows//512)*2000+cols//512
 decoded=(blocks//2000*512+rows%512)*1024000+(blocks%2000*512+cols%512)
 expected=rows*1024000+cols
 assert (expected==decoded).all()
 assert not ((np.roll(decoded,1,axis=2)==expected).all(axis=(1,2))).any()
 assert not ((np.roll(decoded,1,axis=0)==expected).all(axis=(1,2))).any()
 print(4096,'each clean, center, edge, constant, indexing and shifted controls')
if __name__=='__main__':controls()
