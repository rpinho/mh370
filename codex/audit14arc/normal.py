from reweight import *
def az(a):
 # derivative on the sphere, SE normal with positive east component
 slope=np.cos(a*D)*(curve(a+.0001,20000)-curve(a-.0001,20000))/.0002
 return np.arctan2(np.ones_like(slope),-slope)
def reach(a,edges):
 # sin(phi_final) = sin(phi_start) cos(s) + cos(phi_start) cos(azimuth) sin(s)
 z=az(a)
 x=np.sin(a*D);y=-np.cos(a*D)*np.cos(z)
 return (np.arctan2(x,y)[:,None]-np.arcsin(np.clip(np.sin(edges*D)/np.hypot(x,y)[:,None],-1.,1.)))*R/N
def block(n,sd,h):
 anchor=(lat[:,None]+.25*((np.arange(n)+.5)/n-.5)).ravel()
 mu=np.zeros(len(anchor)) if h is None else sgn(anchor,curve(anchor,h))
 cut=reach(anchor,p['lat_edges'])
 assert (np.diff(cut,axis=1)>=0).all() and np.min(np.abs(cut[:,:-1][np.diff(cut,axis=1)==0]),initial=1e6)>40
 # Exact normal CDF masses in intersected row and distance intervals.
 left=np.maximum(cut[:,:-1,None],p['off_edges'][None,None,:-1])
 right=np.minimum(cut[:,1:,None],p['off_edges'][None,None,1:])
 def prob(v):return ndtr((v-mu[:,None,None])/sd)
 result=np.maximum(prob(right)-prob(left),0.)
 result/=(ndtr((40-mu)/sd)-ndtr((-40-mu)/sd))[:,None,None]
 return result.reshape(60,n,60,16).mean(axis=1)
def normal():
 out=[];cache={}
 for n in [16,64]:
  for sd in [10,45]:
   for h in [None,0,40000]:
    mapping=block(n,sd,h)
    for m in ([1,2] if sd==10 else [3]):
     for step,stock in [(20,'hub'),(1.25,'hub'),(1.25,'boeing')]:
      family=priors(step,stock,m)
      base=family['hub'if h is None else 'h%d'%h]
      marginal=base.sum(1)
      for where in ['origin','destination']:
       u=marginal if where=='origin' else norm(marginal/drift)
       transported=np.einsum('i,ijk->jk',u,mapping)
       loss=1-transported.sum()
       if where=='destination':transported*=drift[:,None]
       a=norm(transported)
       for tag,mask in [('published',p['pod_eff']),('native',native)]:
        k=(m,step,stock,h,where,tag)
        prev=cache.get(k,a)
        extra=abs(a-prev).sum()/2
        cache[k]=a
        s=stats(a,base,mask)
        out.append(dict(n=n,m=m,step=step,stock=stock,ft='map'if h is None else h,drift_at=where,mask=tag,loss=loss,convergence=extra,**s))
        if n==64 and tag=='published'and h is None and (m==1 or step==20):
         print(m,step,stock,where,*np.round([loss,extra,*[s[z]for z in ['lat','offset','km','tv','miss','oldrank','common']]],5))
 wr('normal',out)
 print('maximum change',max(q['convergence'] for q in out))
if __name__=='__main__':normal()
