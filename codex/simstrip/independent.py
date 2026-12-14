from arraydata import *
from scipy.stats import spearmanr
from scipy.ndimage import gaussian_filter1d
def rawgrid(x,y):
 z=np.load('blocks.npz')
 L,T,dx,dy,w,h,cols,sz=z['ref'][3]
 tr,rev=transforms(x,y)
 ic=int((T-y)/dy);jc=int((x-L)/dx)
 ii,jj=np.meshgrid(ic+np.arange(-401,402),jc+np.arange(-401,402),indexing='ij')
 arr=np.full(ii.shape,-1,int)
 for i in np.unique(ii//512):
  for j in np.unique(jj//512):
   key=f't3_{i*int(cols)+j}'
   if key not in z.files:continue
   buf=z[key].tobytes()
   v=np.frombuffer(zlib.decompress(buf[4:-4]),'<u2').reshape(512,512)
   cut=(ii//512==i)&(jj//512==j)
   arr[cut]=v[ii[cut]%512,jj[cut]%512]
 U,V=rev.transform(L+(jj+.5)*dx,T-(ii+.5)*dy)
 A=(U+V)/np.sqrt(2);B=(U-V)/np.sqrt(2)
 return A,B,arr
def evaluate(n,x,y):
 A,B,image=rawgrid(x,y)
 m=(abs(A)<=1620)&(abs(B)<=915)
 assert min(image[m])>=0
 i,j=np.where(m);a=A[m];b=B[m];raw=image[m]
 good=(raw>0)&(raw!=256)
 rows=[]
 for along in range(-1500,1501,300):
  for cross in [-800,-400,0,400,800]:
   for shift in [0,2.5,-2.5]:
    mask=(abs(a-along-shift)<=120)&(abs(b-cross-shift)<=90)
    positive=mask&good
    u=raw[positive];s=(u.size/mask.sum())
    if s<.95:continue
    p,q=i[positive],j[positive]
    # local plane + residual, autocorrelations directly between adjacent raster centers
    mat=np.column_stack([np.ones(len(p)),a[positive]-along,b[positive]-cross])
    fit=np.linalg.lstsq(mat,u,rcond=None)[0]
    residual=u-mat@fit
    rho=[];delta=[]
    for h,k in [(0,1),(1,0),(1,1),(-1,1)]:
     v=image[p+h,q+k]
     near=(abs(A[p+h,q+k]-along-shift)<=120)&(abs(B[p+h,q+k]-cross-shift)<=90)&(v>0)&(v!=256)
     W=np.column_stack([np.ones(len(p)),A[p+h,q+k]-along,B[p+h,q+k]-cross])
     r=v-W@fit
     rho.append(np.corrcoef(residual[near],r[near])[0,1]);delta.append(np.sqrt(np.mean((residual[near]-r[near])**2)))
    rows.append(dict(pair=n,along=along,cross=cross,shift=shift,n=len(u),support=s,levels=len(np.unique(u)),mode=np.bincount(u).max()/len(u),mean=u.mean(),sd=u.std(),detrend=residual.std(),rhoX=rho[0],rhoY=rho[1],rhoA=rho[3],rhoB=rho[2],rough=np.mean(delta[:2])))
 # bin width 20 m. central cross-profile and signal gradients along the central corridor.
 bins=np.arange(-1500,1501,20)
 def profile(axis,transverse,half):
  grp=np.round(axis/20).astype(int)+75
  w=(grp>=0)&(grp<len(bins))&(abs(transverse)<=half)
  M=np.bincount(grp[w],minlength=len(bins));U=w&good
  C=np.bincount(grp[U],minlength=len(bins))
  S=np.bincount(grp[U],weights=raw[U],minlength=len(bins))
  Q=np.bincount(grp[U],weights=raw[U]**2,minlength=len(bins))
  value=S/np.maximum(C,1);sd=np.sqrt(np.maximum(0,Q/np.maximum(C,1)-value**2))
  return np.stack([C/np.maximum(M,1),value,sd])
 along=profile(a,b,90);cross=profile(b,a,120)
 ref=(abs(bins)<=800)
 along0=along[:,ref];cross0=cross[:,ref]
 assert np.min(along[0])>.90
 boundaries=[]
 for sign in [-1,1]:
  z=np.flatnonzero((bins*sign>0)&(bins*sign<800)&(cross[0]<.2))
  if len(z):boundaries.append((bins[z].min(),bins[z].max()))
 print(n,'20m bins presence center line min',along[0].min(),'low coverage bands',boundaries)
 span={"C5":450,"C7":165,"C8":175}[n]
 change=abs(np.diff(along[1]))
 for d in [-span,span]:
  idx=abs(bins[:-1]+10-d)<70
  print('change near',d,'peak',change[idx].max(),'control fraction >=',sum(change>=change[idx].max())/len(change))
 prof=[dict(pair=n,offset=bins[j],along_support=along[0,j],along_avg=along[1,j],along_sd=along[2,j],cross_support=cross[0,j],cross_avg=cross[1,j],cross_sd=cross[2,j])for j in range(len(bins))if ref[j]]
 return rows,prof
def summarize():
 saved=[];profiles=[]
 for n,x,y in centers():
  z,c=evaluate(n,x,y)
  saved+=z;profiles+=c
  for shift in [0,2.5,-2.5]:
   ctr=next(q for q in z if q['along']==q['cross']==0 and q['shift']==shift)
   outer=[q for q in z if q['cross']==0 and q['shift']==shift and q['along']]
   distant=[q for q in z if q['cross']!=0 and q['shift']==shift]
   print(n,shift,len(outer),len(distant),'center, central line median, side median, central rank count')
   for key in ['support','levels','mode','mean','sd','detrend','rhoX','rhoY','rhoA','rhoB','rough']:
    print(key,round(ctr[key],4),round(np.median([q[key]for q in outer]),4),round(np.median([q[key]for q in distant]),4),sum(q[key]>=ctr[key]for q in outer))
 save('native',saved);save('profiles',profiles)
if __name__=='__main__':summarize()
