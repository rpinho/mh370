from inputs import *
def indexed(field,loc,dx,x0,y0):
 # Use the same full lattice as the solver. Preserve side of exact half-cell ties.
 xa,ya=(loc-[30,-48])/dx
 bx,by=round((x0-30)/dx),round((y0+48)/dx)
 x=xa-bx;y=ya-by
 i,j=int(x),int(y);a,b=x-i,y-j
 wet=np.isfinite(field[0,:,:,0])
 dry=not wet[j+int(b>=.5),i+int(a>=.5)]
 assert dry==(not wet[int(ya)-by+int(ya%1>=.5),int(xa)-bx+int(xa%1>=.5)])
 assert i>=0 and j>=0 and i+1<wet.shape[1]and j+1<wet.shape[0]
 w=np.outer([1-b,b],[1-a,a])*wet[j:j+2,i:i+2]
 corner=np.nansum(field[:,j:j+2,i:i+2]*w[None,:,:,None],axis=(1,2))/w.sum() if w.sum()else np.zeros((len(field),2))
 if not dry:return False,corner,corner
 sy,sx=np.where(wet)
 best=np.argmin((sy-y)**2+.87*(sx-x)**2)
 return True,field[:,sy[best],sx[best]],corner
def vec(x,y):
 az,_,d=cc.G.inv(*x,*y)
 return np.array([np.sin(np.radians(az)),np.cos(np.radians(az))])*d/1000
def blend(lag,n,b,window):
 return b if 0<lag<=window else n
def bench():
 rng=np.random.default_rng(22387)
 a=rng.normal(size=(3000,2));b=rng.normal(size=(3000,2))
 lag=rng.integers(0,5,3000)
 for j in range(1,5):
  p=np.stack([blend(k,n,v,j)for k,n,v in zip(lag,a,b)])
  assert np.array_equal(p,np.where(((lag>0)&(lag<=j))[:,None],b,a))
  assert np.sum(np.linalg.norm(p-b,axis=1)==0)==((lag>=1)&(lag<=j)).sum()
  assert not np.any(np.all(p==b[rng.permutation(3000)],axis=1)&(lag==0))
 x=rng.uniform([53,-23],[59,-19],(3000,2));v=rng.uniform(-180,180,3000);d=rng.uniform(.5,50,3000)
 y=np.stack(cc.G.fwd(x[:,0],x[:,1],v,d*1000)[:2],-1)
 check=np.stack([vec(z,q) for z,q in zip(x,y)])
 assert np.allclose(np.linalg.norm(check,axis=1),d)
 assert np.max(abs(check[:,0]-np.sin(np.radians(v))*d))<1e-8
 assert np.mean(np.linalg.norm(check-check[rng.permutation(3000)],axis=1))>20
 mask=np.zeros((2,41,41,2));mask[:,19,:]=np.nan
 assert not indexed(mask,np.array([55.755,-21.05]),.1,53.5,-23)[0]
 assert indexed(mask,np.array([55.755,-21.05-1e-8]),.1,53.5,-23)[0]
 print('12000 carry checks, 3000 vector and scrambled controls')
names='nearest hold6 hold12 hold24 carry50 prior gap corner zero'.split()
def study(site):
 hist,origin=history(site)
 def flow(h,pt):
  d=(h-12)//24*24+12;f=(h-d)/24
  fields=np.stack([hist[d][0],hist[d+24][0]if f else hist[d][0]])
  dry,n,c=indexed(fields,pt,.1,*origin)
  return dry,*[21.6*((1-f)*v[0].astype(float)+f*v[1])for v in [n,c]]
 out=[]
 for r in csv.DictReader(open('starts.csv')):
  if r['island']!=site:continue
  h=int(r['hour']);lag=int(r['lag'])
  p=np.array([[float(r[f'x{j}']),float(r[f'y{j}'])]for j in range(6)])
  dry,n,c=flow(h,p[4]);assert dry,(r['id'],h,p[4],origin)
  b=n
  if lag:
   invalid,b,_=flow(h-6*lag,p[4-lag]);assert not invalid,(r,h,p[4-lag])
  true=vec(p[4],p[5]);prev=vec(p[3],p[4]);delay=vec(p[2],p[3])
  e=np.stack([n,blend(lag,n,b,1),blend(lag,n,b,2),blend(lag,n,b,4),blend(lag,n,(n+b)/2,2),prev,delay,c,np.zeros(2)])
  errs=np.linalg.norm(e-true,axis=1)
  out.append([site,r['id'],h,lag,float(r['clearance']),int(r['lost']),*[round(x,7)for x in errs]])
 return out
def summary(out):
 rng=np.random.default_rng(45211);tab=[]
 assert {r[1]for r in out if r[0]=='R'}.isdisjoint({r[1]for r in out if r[0]=='M'})
 for s in ['R','M']:
  for variant in ['all','changed','first','3km','lost','early','late','prior_lag1']:
   sel=[r for r in out if r[0]==s and {'all':True,'changed':r[3]in(1,2),'first':True,'3km':r[4]>3,'lost':r[5],'early':r[2]<350640,'late':r[2]>=350640,'prior_lag1':r[3]==1}[variant]]
   ids=sorted(set(r[1]for r in sel));grp=[]
   if not ids:continue
   for k in ids:
    rs=sorted([r for r in sel if r[1]==k],key=lambda r:r[2]);values=np.array([v[6:]for v in rs])
    grp.append(values[0]if variant=='first'else values.mean(0))
   a=np.stack(grp);diff=a[:,0]-a[:,2]
   boot=diff[rng.integers(len(ids),size=(16384,len(ids)))].mean(1)
   lo,hi=np.quantile(boot,[.025,.975])
   perm=np.mean(diff*rng.choice([-1,1],(16384,len(ids))),axis=1)
   jack=(diff.sum()-diff)/max(1,len(diff)-1)
   tab.append([s,variant,len(ids),len(ids)if variant=='first'else len(sel),*np.round(a.mean(0),6),*np.round([diff.mean(),lo,hi,jack.min(),jack.max()],6),sum(diff>0),sum(diff<0),sum(perm>=diff.mean())])
 save('summary','site group ids starts '+' '.join(names)+' gain lo hi jacklo jackhi win lose sign_ge',tab)
if __name__=='__main__':
 bench();out=study('R')+study('M')
 save('forecasts','site id hour lag clearance lost '+' '.join(names),out)
 summary(out)
