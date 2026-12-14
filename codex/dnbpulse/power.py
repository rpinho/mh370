from measure import *
def run():
 meta,name,x,r,p=retrieve()
 idx=np.where(name=='random')[0]
 d,i,j=meta[idx,:3].T.astype(int)
 # Greedy disjoint anchors, shuffled then sample without replacement
 rng=np.random.default_rng(54321)
 fit=nonover(np.ones(len(idx),bool),d,i,j,rng.uniform(size=len(idx)))
 sel=idx[fit];print('disjoint windows',len(sel))
 if len(sel)<4096:
  ids=rng.choice(sel,4096,replace=True)
 else:ids=rng.choice(sel,4096,replace=False)
 print('distinct selected',len(set(ids)))
 w=x[ids];rows=[]
 for c0 in (24,50,100,150,300):
  for typ,mean in [('zero',0),('negative',-.125),('target',-3.5/24),('positive',.05),('masked',-.125+.1),('neutralized',-.125+.125),('oneSide',-.125),('shuffled',-.125),('offset',-.125)]:
   q=np.zeros_like(w);q[:,5,5]=c0;q[:,6,5]=np.round(.375*c0)
   if typ=='oneSide':q[:,5,6]=np.round(2*mean*c0)
   elif typ=='target':
    q[:,5,4]=np.round(-c0*2/24);q[:,5,6]=np.round(-c0*5/24)
   else:
    u=c0*mean
    q[:,5,[4,6]]=np.floor(u)+(rng.random((len(w),2))<u-np.floor(u))
   if typ=='shuffled':q=rng.permuted(q.reshape(len(q),-1),axis=1).reshape(q.shape)
   if typ=='offset':q=np.roll(q,3,axis=2)
   z=w+q
   b,s,c,m,u,v,f=stats(z)
   primary=valid(z,100,20)
   compat=valid(z,15,5)
   cuts=[('primary',primary),('faint',compat),('unconditional',np.ones(len(z),bool))]
   for key,cut in cuts:
    both=(z[:,5,4]<b)&(z[:,5,6]<b)
    rows.append(dict(input=c0,type=typ,selection=key,n=len(z),accepted=cut.sum(),negative=(cut&(f<0)).sum(),both=(cut&both).sum(),mean05=(cut&(f<=-.05*c)&(c>0)).sum(),mean125=(cut&(f<=-.125*c)&(c>0)).sum(),mean145=(cut&(f<=-3.5/24*c)&(c>0)).sum(),abs35=(cut&(f<=-3.5)).sum()))
 write('sensitivity',rows)
 z=w.copy();z[:,5,5]+=150;z[:,6,5]+=56;z[:,5,[4,6]]-=19
 b,s,c,m,u,v,f=stats(z);det=f<-.05*c
 k=valid(z)
 print('positive recovery',k.sum(),(k&det).sum())
 assert k.sum()>3700 and (k&det).sum()>3700
 z[:,5,[4,6]]+=19
 b,s,c,m,u,v,f=stats(z);assert np.count_nonzero(valid(z)&(f<-.05*c))<20
if __name__=='__main__':run()
