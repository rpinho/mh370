from area import *
from scipy import ndimage as nd
import zlib,struct
from functools import lru_cache
def save(name,rows,fields):
 with open(name+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(fields.split())
  w.writerows(rows)
@lru_cache(None)
def load():
 with np.load('tiles.npz')as z:
  ref=z['ref'];n=needs(ref)[1];key={f't1_{q}'for q in n}
  assert set(z.files)==key|{'ref'}
  l,t,dx,dy,w,h=ref[1];width=int((w+511)//512)
  jj=np.array(n)%width;ii=np.array(n)//width
  out=np.zeros((ii.ptp() if hasattr(ii,'ptp')else np.ptp(ii))+1)
  hi,wid=(np.ptp(ii)+1)*512,(np.ptp(jj)+1)*512
  out=np.full((hi,wid),-1,np.int16)
  for block,a,b in zip(n,ii-ii.min(),jj-jj.min()):
   raw=z[f't1_{block}'].tobytes()
   assert struct.unpack_from('<I',raw)[0]==len(raw)-8 and raw[-4:]==raw[-8:-4]
   tile=np.frombuffer(zlib.decompress(raw[4:-4]),'u1').reshape(512,512)
   out[a*512:(a+1)*512,b*512:(b+1)*512]=tile
  return (l,t,dx,dy),out,ii.min()*512,jj.min()*512
def ij(x,y):
 (l,t,dx,dy),*_=load()
 return np.floor((t-y)/dy).astype(int),np.floor((x-l)/dx).astype(int)
def grid(angle=0):
 _,data,di,dj=load()
 w,h=(20000,17000)if angle==0 else (18400,15250)
 u=np.arange(-w,w+1,5);v=np.arange(-h,h+1,5)
 mat=np.empty((len(v),len(u)),'u1')
 for start in range(0,len(v),90):
  x,y=xy(u[None,:],v[start:start+90,None],55.5563+angle)
  i,j=ij(x,y)
  val=data[i-di,j-dj];assert val.min()>=0
  mat[start:start+90]=val
 return u,v,mat
def response(z):
 s=nd.gaussian_filter1d(z,1.5,axis=-1)
 hp=s-nd.gaussian_filter1d(s,10.,axis=-1)
 step=np.roll(s,-2,axis=-1)-np.roll(s,2,axis=-1)
 return np.maximum(abs(hp),abs(step)),step
def profile(mat,iv,side,model='mean',lo=75,hi=300):
 a=iv+side*np.arange(590+lo,590+hi,5)//5
 if model=='mean':return mat[a].mean(0)
 return np.median(mat[a],axis=0)
def select(x,idx,shifts=(-375,370)):
 matrix,step=response(x)
 offsets=idx[:,None]+np.array(shifts)[None,:]//5
 index=offsets[:,:,None]+np.arange(-12,13)[None,None,:]
 j=np.argmax(matrix[index],axis=-1)
 p=offsets-12+j
 return matrix[p],step[p],step[offsets],p
def score(M,iv,ix,model='mean',lo=75,hi=300,shifts=(-375,370)):
 a,b=map(np.array,[iv,ix])
 out=[]
 for i in a:
  result=[select(profile(M,i,side,model,lo,hi),b,shifts) for side in [-1,1]]
  out.append(np.stack([np.concatenate(pair,axis=1) for pair in zip(*result)],axis=1))
 return np.stack(out)
def qmatch(A,ref):
 pair=np.sort(A[...,0,:].reshape(A.shape[:-2]+(2,2)).min(-1),axis=-1)
 target=np.sort(ref[0].reshape((2,2)).min(-1))
 match=(pair>=target-1.e-7).all(-1)
 secondary=pair[...,0]>=target[0]-1.e-7
 sign=(np.sign(A[...,1,:])==np.sign(ref[1])).all(-1)
 exact=(np.sign(A[...,2,:])==np.sign(ref[2])).all(-1)
 raw=(A[...,0,:].reshape(A.shape[:-2]+(2,2)).min(-1)>=ref[0].reshape((2,2)).min(-1)-1.e-7).all(-1)
 strict=raw&sign&exact
 val=(pair/target).min(-1)
 return np.stack([match,secondary,strict],-1),val
def test():
 rng=np.random.default_rng(716)
 x=np.arange(-1000,1001,5)
 n=4096
 p=0
 for i in range(0,n,128):
  z=rng.integers(-50,50,128)*5
  X=x[None,:]-z[:,None]
  affected=(X>=-375)&(X<370)
  noise=rng.normal(0,1,X.shape)
  a,_=response(noise+affected*35+120)
  b,_=response(noise+120)
  for v in [-375,370]:
   near=abs(X-v)<=60
   assert np.all(np.max(a*near,axis=1)>20)and np.all(np.max(b*near,axis=1)<4)
  wrong=z[::-1]
  p+=sum(np.logical_and.reduce([np.max(a*(abs(x[None,:]-wrong[:,None]-v)<=60),axis=1)>20 for v in [-375,370]]))
 assert p<1200
 print('4096 planted steps and negative profiles, shuffled within short range survived',p)
 # Window emptiness independent integral and brute
 m=rng.random((512,512))<.002
 area=np.pad(m.cumsum(0).cumsum(1),((1,0),(1,0)))
 i,j=rng.integers(20,480,(2,4096))
 check=area[i+10,j+20]-area[i-10,j+20]-area[i+10,j-20]+area[i-10,j-20]
 assert np.array_equal(check,[m[r-10:r+10,c-20:c+20].sum()for r,c in zip(i,j)])
 print('4096 occupancy tests')
def occupied(m,i,j):
 if np.min(m)>0:return np.zeros((len(i),len(j)),bool)
 y,x=np.where(m==0)
 # Empty reference box ±900 m across and ±750 m along
 count=np.zeros((len(i)+1,len(j)+1),int)
 i0=np.searchsorted(i,y-180);i1=np.searchsorted(i,y+180,'right')
 j0=np.searchsorted(j,x-150);j1=np.searchsorted(j,x+150,'right')
 for a,b,sgn in [(i0,j0,1),(i1,j0,-1),(i0,j1,-1),(i1,j1,1)]:
  np.add.at(count,(a,b),sgn)
 return count.cumsum(0).cumsum(1)[:-1,:-1]>0
