import numpy as np
def stitch(x,y,n,tiles,w=512,pad=270):
 xt=x+np.arange(-pad,pad+1);yt=y+np.arange(-pad,pad+1)
 box=np.block([[tiles[j*n+i] for i in range(xt[0]//w,xt[-1]//w+1)] for j in range(yt[0]//w,yt[-1]//w+1)])
 z=box[yt[0]%w:yt[0]%w+len(yt),xt[0]%w:xt[0]%w+len(xt)]
 assert z.shape==(2*pad+1,2*pad+1)
 assert z[pad,pad]==tiles[(y//w)*n+x//w][y%w,x%w]
 return z
def controls():
 rng=np.random.default_rng(245477)
 h,w=5,12
 for i in range(4096):
  z=np.zeros((h*w,h*w),np.uint8)
  x,y=rng.integers(13,h*w-13,2)
  u,v=rng.integers(-9,10,2)
  z[y+v:y+v+3,x+u:x+u+3]=rng.integers(1,256)
  t={j*h+k:z[j*w:(j+1)*w,k*w:(k+1)*w]for j in range(h) for k in range(h)}
  q=stitch(x,y,h,t,w,11)
  assert np.array_equal(q,z[y-11:y+12,x-11:x+12])
  assert (q>0).sum()==9 and not np.array_equal(np.roll(q,1,axis=0),q)
  assert int(q[11,11]>0)==int(-2<=u<=0 and -2<=v<=0)
  assert np.count_nonzero(stitch(x,y,h,{k:a*0 for k,a in t.items()},w,11))==0
 s=rng.uniform(-1,1,(4096,2))
 a=np.arange(-3,4)
 fields=s[:,0,None,None]*a[None,:]+s[:,1,None,None]*a[::-1,None]-4000
 assert np.allclose((fields[:,3,4]-fields[:,3,2])/2,s[:,0])
 assert np.allclose((fields[:,2,3]-fields[:,4,3])/2,s[:,1])
 assert not np.isclose(s,np.roll(s,1,axis=0),atol=1e-9,rtol=0).any()
 print('4096 planted masks, zero masks, shifted coordinates and depth planes checked')
if __name__=='__main__':controls()
