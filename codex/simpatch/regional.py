from test import *
def limits(v,w,ep,j,radius):
 s,V=sat(ep);S=s[j];sv=V[j]
 o=m.xyz(*centre,0)
 line=m.unit(S-o)
 base=112-K*(line@sv)-L*m.unit(S-peri)@sv
 normal=m.xyz(*centre,1)-o
 k=line@normal
 dl=(radius+13000)/35000000
 dk=dl+radius/6300000.+1e-8
 z=v[...,2]
 hr=constants(ep,500)['hor']
 eps=hr*(norm(v[...,:2])+4*np.sqrt(2)/w)+K*(dk*abs(z)+(k+dk)*.3048/w+dl*norm(sv))
 mid=base+K*k*z
 return (mid-eps).min(1),(mid+eps).max(1)
def control():
 rng=np.random.default_rng(981);n=8192
 for j,t in enumerate([m.t0,m.t1]):
  d=rng.uniform(0,50000,n)
  x,y,_=m.geod.fwd(*[np.full(n,z)for z in centre],rng.uniform(0,360,n),d)
  h=rng.uniform(2,12500,n);u,v,w=rng.uniform(-200,200,(3,n))
  freq=m.frequency(t,x,y,h,np.hypot(u,v)/m.K,np.degrees(np.arctan2(u,v)),-38,down=-w)
  a,b=limits(np.stack([u,v,w],1)[:,None,:],4,'spline',j,d[:,None])
  assert np.all((a<=freq)&(b>=freq))
  fail=np.sum((a>freq[::-1])|(b<freq[::-1]))
  assert fail>7000
  print('injections',len(d),'shuffled rejects',fail)
def run():
 control();out=[]
 for ep in ['spline','linear']:
  for bias in [0,10]:
   for case,p in dataset():
    for w in [1,2,4]:
     f=data(case,p,w,ep,bias)
     if not f:continue
     a,b,v,u=cells(p,'w'+str(w),lag)
     ix=np.searchsorted(a,[r[3]for r in f])
     r=np.array([f1[5:]for f1 in f])
     dd=r[:,::2]*1.01+812
     hh=np.maximum(0,r[:,1::2]-1)
     geo=frame(*centre,ep)
     def allowed(t,n):
      lo0,hi0=limits(v[ix],w,ep,0,dd[:,0,None]+t[:,None])
      lo1,hi1=limits(u[ix],w,ep,1,dd[:,1,None]+t[:,None])
      lower=np.maximum(np.maximum(182-hi0-18-6,-2-hi1-18),-bias)
      upperc=np.minimum(np.minimum(182-lo0+28,-2-lo1+28),130+bias)
      return (lower<=upperc)&(scale(upper(dd+t[:,None],hh,geo))<=n)
     for n in [1,2]:
      left=np.zeros(len(f));right=left+25000
      possible=allowed(right,n)
      for _ in range(20):
       mid=(left+right)*.5;ok=allowed(mid,n)
       left=np.where(ok,left,mid);right=np.where(ok,mid,right)
      for k in np.flatnonzero(possible):
       row=f[k]
       out.append(dict(case=case,ep=ep,w=w,bias=bias,scale=n,a=round(row[3],5),b=round(row[4],5),tail=int(left[k])))
   for case in [3,4,5,6,10]:
    good=[r for r in out if r['case']==case and r['bias']==bias and r['ep']==ep]
    print(ep,bias,case,len(good),*[min([r['tail']for r in good if r['scale']==n],default=None)for n in [1,2]])
 save('regional',out)
if __name__=='__main__':run()
