from measure import stats,write
import numpy as np
def select(x):
 a=np.lib.stride_tricks.sliding_window_view(x,(11,11),axis=(1,2))
 b=a[:,:, :,5,5]
 m=a[:,:,:,3:8,3:8].max((3,4))
 i,r,k=np.where((b==m)&(b>=8))
 w=a[i,r,k]
 bg,s,c,o,up,down,f=stats(w)
 full=(s>0)&(c>=8*s)&(c<20*s)
 v=np.maximum(up,down)>=4.893611*s
 t=f<=-1.61242945*s
 return i,r+5,k+5,c,s,up,down,f,full,v,t
def ctl():
 rng=np.random.default_rng(753)
 z=np.round(rng.normal(0,1.8,(4096,16,16)))
 y=z.copy();y[:,7,7]+=24;y[:,6,7]+=13;y[:,7,[6,8]]-=6
 for key,w in [('blank',z),('positive',y),('offset',np.roll(y,6,axis=2)),('scrambled',rng.permuted(y,axis=2))]:
  i,r,k,c,s,u,d,f,ok,v,t=select(w)
  n=sum(ok&v&t)
  print(key,len(i),sum(ok),n)
  if key=='positive':assert n>700
  else:assert n<100
def run():
 ctl()
 a=np.load('black.npz')
 slot,idx,num,ham,seq=a['meta'].T
 x=a['x'].astype(float)
 out=[];pairs=[]
 fixed=x.copy()
 for h in (0,1):
  for ss in range(5,33):
   b=(seq==ss)&(ham==h)
   fixed[b]-=np.median(x[b],axis=0)
 for sector,ix in [('BB',0),('SV',1)]:
  raw=x[:,ix];ok=(raw.min((1,2,3))>0)&(raw.max((1,2,3))<16383)
  a,b=fixed[:,ix].transpose((2,0,1,3))
  for shift in [0,8]:
   u=np.roll(b,shift,axis=2)
   for method,y in [('mean',(a+u)/2),('min',np.minimum(a,u))]:
    i,r,k,c,s,p,d,f,full,v,t=select(y)
    full&=ok[i]
    both=(a[i,r,k]>=.25*c)&(u[i,r,k]>=.25*c)
    for typ,q in [('ALL',full),('both',full&both)]:
     out.append(dict(sector=sector,shift=shift,method=method,group=typ,n=q.sum(),vertical=sum(q&v),dark=sum(q&t),joint=sum(q&v&t),targetDir=sum(q&t&(p>=4.893611*s)),targetDet6=sum(q&v&t&(r==6))))
    for n in np.where(full&v&t)[0]:
     ic=i[n]
     pairs.append(dict(sector=sector,shift=shift,method=method,file=slot[ic],scan=idx[ic],HAM=ham[ic],seq=seq[ic],det=r[n],k=k[n],center=c[n],scale=s[n],pred=p[n],succ=d[n],flank=f[n],A=a[ic,r[n],k[n]],B=u[ic,r[n],k[n]]))
 write('black2',out)
 if pairs:write('pairs',pairs)
 print('pairs',len(pairs))
if __name__=='__main__':run()
