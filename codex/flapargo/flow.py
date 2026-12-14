from data import *
def vec(p,q):
 p,q=np.broadcast_arrays(p,q)
 a,_,d=G.inv(p[...,0],p[...,1],q[...,0],q[...,1]);r=np.radians(a)
 return d[...,None]*np.stack([np.sin(r),np.cos(r)],axis=-1)/1000
def norm(a):return np.linalg.norm(a,axis=-1)
def transport(p,t,h,grid,wind,z,alpha,dtmax=.5):
 n=int(np.ceil(np.max(h)/dtmax));step=h/n
 def deriv(g,a):
  x,y=a.T;phi=np.deg2rad(y)
  uv=grid(np.column_stack([g,z,y,x]))
  if np.any(alpha):uv+=wind(np.column_stack([g,y,x]))*alpha[:,None]
  e=.00669437999014;w=1-e*np.sin(phi)**2
  return np.rad2deg(3600*np.sqrt(w)[:,None]*uv/6378137*np.column_stack([1/np.cos(phi),w/(1-e)]))
 for i in range(n):
  g=t+i*step;k=step[:,None]
  a=deriv(g,p);b=deriv(g+step/2,p+k*a/2);c=deriv(g+step/2,p+k*b/2);d=deriv(g+step,p+k*c)
  p=p+k*(a+2*b+2*c+d)/6
 return p
def read():
 rec=[r for r in csv.DictReader(open('fixes.csv')) if r['keep']=='1']
 for key in sorted({(r['id'],r['cycle'])for r in rec}):
  g=[r for r in rec if (r['id'],r['cycle'])==key]
  t=np.array([float(r['hour'])for r in g])
  assert np.all(np.diff(t)>0)and np.max(np.diff(t))<4 and np.ptp(t)<15
  yield key,g,t,np.array([[float(r['lon']),float(r['lat'])] for r in g])
def radius(g):return {'1':1.5,'2':.5,'3':.25}[g['cls']]
def run():
 rows=[];full=[];stress=[];samples=[];W=wind();B=bran()
 rng=np.random.default_rng(53762)
 for key,g,t,p in read():
  H=hycom(int(g[0]['time'][8:10]))
  info=dict(id=key[0],cycle=key[1])
  i,j=np.triu_indices(len(t),k=1)
  r=[radius(k)for k in g]
  obs=vec(p[i],p[j]);v=norm(obs)
  pred=[transport(p[i],t[i],t[j]-t[i],grid,W,np.full(len(i),z),np.zeros(len(i)))for grid,z in [(H,0),(B,2.5)]]
  for k,(a,b) in enumerate(zip(i,j)):
   rows.append(dict(**info,first=g[a]['time'],last=g[b]['time'],hours=t[b]-t[a],km=v[k],class_sum=r[a]+r[b],east=obs[k,0],north=obs[k,1],herr=norm(vec(pred[0],p[j]))[k],berr=norm(vec(pred[1],p[j]))[k]))
  design=[]
  for mincl in [1,2,3]:
   use=np.flatnonzero([int(k['cls'])>=mincl for k in g]);l=use[0];u=use[-1]
   for alpha,phase,depthH,depthB in [(0,0,0,2.5),(.005,0,0,2.5),(.012,0,0,2.5),(0,-3,0,2.5),(0,3,0,2.5),(0,0,2.5,2.5),(0,0,6,7.5)]:
    design.append((mincl,l,u,alpha,phase,depthH,depthB))
  cl,l,u,alpha,phase,zh,zb=map(np.array,zip(*design))
  h=t[u]-t[l]
  H1=transport(p[l],t[l]+phase,h,H,W,zh,alpha)
  B1=transport(p[l],t[l]+phase,h,B,W,zb,alpha)
  for k,(m,a,b,w,ph,dh,db) in enumerate(design):
   dx=vec(p[[a]],p[[b]])[0];hh=vec(p[[a]],H1[[k]])[0];bb=vec(p[[a]],B1[[k]])[0]
   aa=int(g[a]['cls']);ab=int(g[b]['cls'])
   err=norm(dx-hh);berr=norm(dx-bb)
   full.append(dict(**info,cl=m,n=sum(int(a['cls'])>=m for a in g),first=g[a]['time'],last=g[b]['time'],hours=h[k],firstcl=aa,lastcl=ab,alpha=w,phase=ph,zh=dh,zb=db,obs=norm(dx),speed=norm(dx)/h[k]/3.6,east=dx[0],north=dx[1],he=hh[0],hn=hh[1],be=bb[0],bn=bb[1],herr=err,berr=berr,sep=norm(hh-bb),winner='H' if err<berr else 'B'))
  # Re-integrate at perturbed start positions. Uniform disks are stresses only.
  for m in [1,3]:
   use=np.flatnonzero([int(k['cls'])>=m for k in g]);a=use[0];b=use[-1]
   for mode in ('class','km1','ellipse'):
    if mode=='ellipse' and not (g[a]['ellipse']and g[b]['ellipse']):continue
    def radius_for(q):return (r[q] if mode=='class' else 1. if mode=='km1' else float(g[q]['ellipse'])/1000)
    count=4096
    def perturb(q):
     return np.stack(G.fwd(*np.tile(p[q][:,None],(1,count)),rng.uniform(0,360,count),1000*radius_for(q)*np.sqrt(rng.random(count)))[:2],axis=-1)
    start=perturb(a);end=perturb(b)
    errors=[]
    for model,d in [(H,0),(B,2.5)]:
     y=transport(start,np.full(count,t[a]),np.full(count,t[b]-t[a]),model,W,np.full(count,d),np.zeros(count))
     errors.append(norm(vec(y,end)))
    diff=errors[0]-errors[1]
    stress.append(dict(**info,cl=m,mode=mode,n=count,start=radius_for(a),stop=radius_for(b),Hwins=int((diff<0).sum()),Bwins=int((diff>0).sum()),minimum=diff.min(),maximum=diff.max()))
  # regressions at measured times per cycle
  dt=t-t[0];a=np.column_stack([dt,np.ones(len(dt))]);h=np.full(len(t),t[0])
  def trend(x):return np.linalg.lstsq(a,vec(p[0],x),rcond=None)[0][0]*dt[-1]
  delta=trend(p)
  out=dict(**info,obs_e=delta[0],obs_n=delta[1])
  for model,d,k in [(H,0,'H'),(B,2.5,'B')]:
   y=transport(np.tile(p[0],(len(t),1)),h,dt,model,W,np.full(len(t),d),np.zeros(len(t)))
   q=trend(y);out[k+'east']=q[0];out[k+'north']=q[1];out[k+'error']=norm(delta-q)
  samples.append(out)
 write('pairs',rows);write('tests',full);write('stress',stress);write('slopes',samples)
if __name__=='__main__':run()
