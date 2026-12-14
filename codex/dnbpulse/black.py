import numpy as np
from measure import write
from noise import line

def contrasts(z,k):
 c=z[np.arange(len(z)),k]
 ring=np.abs(np.arange(16)-k[:,None])>=3
 mid=np.median(z[ring].reshape(-1,11),axis=1)
 noise=1.4826*np.median(abs(z[ring].reshape(-1,11)-mid[:,None]),axis=1)
 sides=z[np.arange(len(z))[:,None],k[:,None]+np.array([-1,1])]-mid[:,None]
 return c-mid,noise,sides
def screen(z):
 k=z.argmax(1)
 idx=(k>=3)&(k<=12)
 k=k.clip(3,12)
 c,s,f=contrasts(z,k)
 return k,c,s,f,idx&(s>0)
def ctl():
 rng=np.random.default_rng(23)
 n=4096
 x=np.round(rng.normal(865,3,(n,16)))
 k,c,s,f,ok=screen(x)
 assert not (ok&(c>=100)).any()
 a=x.copy();a[:,7]+=200;a[:,6]-=25;a[:,8]-=25
 k,c,s,f,ok=screen(a)
 assert (ok&(c>=100)&(f.mean(1)<-.05*c)).sum()>4000
 kc,cc,ss,ff,ii=screen(np.roll(a,7,axis=1))
 assert not ii.any()
 assert (contrasts(a,k)[0]>=100).all() and not (contrasts(a,np.roll(k,1)+3)[0]>=100).any()
 print('cal controls 4096',sum(ok),sum(ok&(c>=100)&(f.mean(1)<-.05*c)))
def run():
 ctl()
 a=np.load('black.npz')
 slot,idx,num,ham,seq=a['meta'].T
 assert len(np.unique(num))==len(num)
 x=a['x'].astype(float)
 fixed=x.copy()
 for h in (0,1):
  for s in range(5,33):
   b=(seq==s)&(ham==h)
   fixed[b]-=np.median(x[b],axis=0)
 rows=[];noise=[];cases=[]
 t=seq.repeat(16)
 loc=np.arange(len(t))
 masks={'all':t>0,'seq9':t==9,'seq24':t==24,'same_det_HAM':(loc%16==6)&(ham.repeat(16)==0)}
 for st in [5,12,19,26]:masks[str(st)+'-'+str(st+6)]=(t>=st)&(t<st+7)
 for method,values in [('raw',x),('bias',fixed)]:
  for view,ix in [('BB',0),('SV',1)]:
   z=values[:,ix].reshape(-1,2,16)
   raw=x[:,ix].reshape(-1,2,16)
   ok=(raw.min((1,2))>0)&(raw.max((1,2))<16383)
   for channel,profile in [('A',z[:,0]),('B',z[:,1]),('mean',z.mean(1))]:
    k,c,s,f,q=screen(profile)
    p=b=np.zeros(len(z),bool)
    for stage in range(2):
     v=z[:,stage]
     u=contrasts(v,k)
     w=contrasts(v,3+(k-3+5)%10)
     test=(u[0]>=.25*c)&(u[0]>=5*u[1])
     shift=(w[0]>=.25*c)&(w[0]>=5*w[1])
     p=test if stage==0 else test&p
     b=shift if stage==0 else shift&b
    for group,sub in masks.items():
     meet=sub&q&ok
     for kind,cond in [('bright',(c>=100)&(c>=20*s)),('weak',(c>=15)&(c<40)&(c>=5*s)),('similar',(c>=12*s)&(c<20*s))]:
      for title,track in [('any',meet&cond),('shared',meet&cond&p)]:
       if not np.any(track):continue
       v=f[track]/c[track,None];a1=v.mean(1)
       rows.append(dict(method=method,view=view,group=group,channel=channel,flux=kind,classAB=title,n=track.sum(),shifted=sum(track&b),med=np.median(a1),medianL=np.median(v[:,0]),medianR=np.median(v[:,1]),minF=a1.min(),negBoth=sum((v<0).all(1)),under125=sum(a1<=-.125),under145=sum(a1<=-3.5/24)))
       if title=='any' and group=='all' and kind=='bright':
        for m in np.where(track)[0]:
         ii=m//16
         cases.append(dict(method=method,view=view,channel=channel,granule=slot[ii],scan=idx[ii],seq=seq[ii],det=m%16,k=k[m],shared=int(p[m]),peak=c[m],L=f[m,0],R=f[m,1],F=f[m].mean()/c[m]))
     # per-block noise diagnostic at middle of vector. Robustness by amplitude clipping.
     y=profile[ok&sub,2:13]
     diff=y-np.median(y,axis=1,keepdims=True)
     for clip in [0,20]:
      est=line(np.clip(diff,-clip,clip) if clip else y)
      noise.append(dict(method=method,view=view,group=group,channel=channel,clip=clip,n=len(y),disjoint=est[0],lag2=est[1],lag3=est[2]))
 write('black',rows);write('blacknoise',noise);write('blackcases',cases)
if __name__=='__main__':run()
