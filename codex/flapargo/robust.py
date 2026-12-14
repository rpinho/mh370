from flow import *
def combined():
 # additional post hoc challenge to sole stable observation. Independent 1 km disks at both endpoints, combined nuisances.
 W=wind();B=bran();out=[]
 rng=np.random.default_rng(907054);count=4096
 for key,g,t,p in read():
  if key[0]!='5901664':continue
  H=hycom(int(g[0]['time'][8:10]))
  for m in [1,3]:
   use=np.flatnonzero([int(a['cls'])>=m for a in g]);a=use[0];b=use[-1]
   def perturb(q):return np.stack(G.fwd(*np.tile(p[q][:,None],(1,count)),rng.uniform(0,360,count),1000*np.sqrt(rng.random(count)))[:2],axis=-1)
   start=perturb(a);end=perturb(b)
   phase=rng.uniform(-3,3,count)
   depths=rng.uniform(0,6,count)
   windages=rng.uniform(0,.012,count)
   for label in ('air','depth','all'):
    errors=[]
    for model,z in [(H,np.zeros(count)),(B,np.full(count,2.5))]:
     alpha=np.zeros(count)if label=='depth' else windages
     z0=z if label=='air' else np.maximum(z,depths)
     y=transport(start,t[a]+phase,np.full(count,t[b]-t[a]),model,W,z0,alpha)
     errors.append(norm(vec(y,end)))
    diff=errors[0]-errors[1]
    out.append(dict(id=key[0],cycle=key[1],min_class=m,mode=label,n=count,Hwins=int((diff<0).sum()),Bwins=int((diff>0).sum()),Bbeatsfixed=int((errors[1]<norm(vec(start,end))).sum()),minimum=diff.min(),median=np.median(diff),maximum=diff.max()))
 write('combined',out)
if __name__=='__main__':combined()
