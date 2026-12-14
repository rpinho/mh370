from model import *
# Worst-case bounded envelope for nearby horizontal residual and nuisance terms is independently checked.
def scan(k,a):
 T,q,v=pairs(a,1,.125)
 ylist=np.unique(np.r_[-np.arange(25.,40.),-37.75]);angles=np.arange(0.,360.,30)
 best=0;records=[]
 for y in ylist:
  # 1/8-second screen already includes 1 second. Evaluate all rotations without derivative shortcuts.
  for i in range(0,len(T),3000):
   tt=T[i:i+3000];n=len(tt)
   ang=np.repeat(angles,n)
   qq=np.tile(q[:,i:i+n],(1,len(angles),1));vv=np.tile(v[:,i:i+n],(1,len(angles),1))
   x,u,w,b,f,g=calc(qq,vv,y,ang)
   gap=f-g;best=max(best,gap.max())
   for b0 in [18400,18380,18420,18360,18440]:
    if b0==18400:xx,bb,ff,gg=x,b,f,g
    else:xx,_,_,bb,ff,gg=calc(qq,vv,y,ang,b0)
    keep=(ff-gg>=152-1e-8)&(ff-gg<=210+1e-8)
    if not keep.any():continue
    X,B,F,H=xx[keep],bb[keep],ff[keep],gg[keep]
    d=tm(b0,B)
    for bias in [-10,0,10]:
     for hot in [False,True]:
      for ep in [13,6.5]:
       ok=match(F,H,ep,hot,bias)&(d<=ep/13)
       if ok.any():
        jj=np.flatnonzero(keep)[ok];r=jj%n
        z=np.argmin(tt[r]);j=jj[z]
        records.append(dict(k=k,y=y,b0=b0,bias=bias,hot=int(hot),eps=ep,n=len(r),first=tt[r].min(),last=tt[r].max(),remaining=len(a)-1-tt[r].min()-dt,example_heading_shift=ang[j],lon=X[ok][z],h=qq[0,j,2],f=F[ok][z],g=H[ok][z],b1=B[ok][z]))
 return k,best,records
if __name__=='__main__':
 import concurrent.futures as cf
 out=[]
 with cf.ProcessPoolExecutor(3)as pool:
  jobs=[pool.submit(scan,k,a)for k,a in tracks()]
  for job in jobs:
   k,best,r=job.result();print(k,round(float(best),3),len(r),flush=True)
   out.extend(r)
 write('rotations',out)
