from links import *
def search():
 t,angle,s,k,q,v=testbase()
 out=[];stats=[]
 for n,x,y in candidates():
  if n not in ['C5','C6','C7','C8','C10']:continue
  for tail in ['zero','last','inward']:
   Q=q.copy();u=x;w=y
   if tail=='last':
    for key,P in data():
     if key not in k:continue
     end=P[-1]-P[-2];east,north=-end[:2]*P[-1,2]/end[2]
     delta=rotate(np.broadcast_to([east,north,0.],(len(k),3)),angle,s)
     Q[k==key]-=delta[k==key,None,:]
   if tail=='inward':
    normal=unit(state(-30.584,'hermite')[0]-vec(x,y,0))
    az=np.degrees(np.arctan2(*inner(normal,frame(x,y))[:2]))
    u,w,_=g.fwd(x,y,az,2000)
   obs=[]
   for ep in ['hermite','linear']:
    b,f=exact(u,w,Q,v,ep);obs.append([b,f])
   b,f=np.stack([np.stack(r)for r in obs],-2)
   z=abs(margins(b)).max((1,2,3))
   for tight in [False,True]:
    # common startup is stricter than checking the two ephemerides separately
    hh=freq(f.max(1),f.min(1),tight)
    best=np.maximum(z,hh/25+1)
    idx=np.argmin(best)
    out.append(dict(n=n,tail=tail,tight=tight,npass=sum(best<=1),noReflection=sum((best<=1)&(s>0)),k=k[idx],t=t[idx],angle=angle[idx],sign=s[idx],z=z[idx],freq=hh[idx],b0=b[idx,0,0],b1=b[idx,0,1],f0=f[idx,0,0],f1=f[idx,0,1],other0=f[idx,1,0],other1=f[idx,1,1]))
    if tight:
     print(n,tail,'both strict',sum(best<=1),'non-reflected',sum((best<=1)&(s>0)),'best',best.min())
     if n=='C10' or tail!='last':continue
     rng=np.random.default_rng(69386+int(n[1:]))
     az=rng.uniform(0,360,4096);rad=np.sqrt(rng.uniform(500**2,15000**2,4096))
     U,W,_=g.fwd(*np.broadcast_arrays(x,y,az,rad))
     vecs=np.broadcast_to(Q[idx],(4096,2,3));vels=np.broadcast_to(v[idx],(4096,2,3))
     B,F=np.stack([exact(U,W,vecs,vels,ep)for ep in ('hermite','linear')],-2)
     mask=(abs(margins(B)).max((1,2,3))<=1)&(freq(F.max(1),F.min(1),True)<=0)
     paid=view(D,U,W).any(1)
     stats.append(dict(n=n,total=len(mask),passed=sum(mask),visible=sum(paid),visiblepass=sum(paid&mask),blank=sum(~paid),blankpass=sum(~paid&mask)))
 save('witness',out);save('shifted',stats)
def review():
 for q in read('review'):
  if q['id']not in ('new5','new6'):continue
  n,x,y=candidates()[6];row=next(q for q in read('pairs')if q['n']=='C7')
  a,b=float(row['x']),float(row['y'])
  d=[g.inv(float(q['lon']),float(q['lat']),u,v)[2]for u,v in [(x,y),(a,b)]]
  print(q['id'],'distances',d)
  assert min(d)<100
if __name__=='__main__':review();search()
