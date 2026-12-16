import forcing
import numpy as np,csv
z=forcing.load()
O=z['ocean'];W=z['wind'].astype(float)
X,Y=z['x'],z['y']
P=np.loadtxt('launch.csv',delimiter=',',skiprows=1)[:,::-1]*[1,-1]
six=np.isin(-P[:,1],[34.5,35,35.5,37,37.5,38])
assert six.sum()==6 and len(P)==31
def norm(v):return np.hypot(v[...,0],v[...,1])
def unit(v):
 n=norm(v)[...,None]
 return v/np.where(n==0,1,n)
def rot(v):
 a=np.radians(20)
 return np.stack([v[...,0]*np.cos(a)-v[...,1]*np.sin(a),v[...,0]*np.sin(a)+v[...,1]*np.cos(a)],-1)
def distance(p,q):
 a,b=np.radians(p),np.radians(q)
 h=np.sin((b[...,1]-a[...,1])/2)**2+np.cos(a[...,1])*np.cos(b[...,1])*np.sin((b[...,0]-a[...,0])/2)**2
 return 12742.0176*np.arcsin(np.sqrt(h))
def bilinear(field,x,y):
 i,j=np.floor(x).astype(int),np.floor(y).astype(int)
 assert i.min()>=0 and j.min()>=0 and i.max()+1<field.shape[2] and j.max()+1<field.shape[1]
 a,b=(x-i)[:,None],(y-j)[:,None]
 def row(l):
  left,right=field[:,l,i],field[:,l,i+1]
  assert left.min()>-32768 and right.min()>-32768
  return left*(1-a)+right*a
 return row(j)*(1-b)+row(j+1)*b
def ocean(p,t):
 j=int(t+.5);f=t-ztime[j]
 assert 0<=f<=1
 v=bilinear(O[j:j+2],(p[:,0]-60)*10,(p[:,1]+47)*10)
 return .0003051851*(v[0]*(1-f)+v[1]*f)
def winds(p,k):
 t0,t1=next((a,b) for a,b in [(0,96),(96,216),(216,340),(340,460)] if a<=k<b)
 x,y=np.interp(p[:,0],X,np.arange(len(X))),np.interp(p[:,1],Y,np.arange(len(Y)))
 assert p[:,0].min()>X[0] and p[:,0].max()<X[-1] and p[:,1].min()>Y[0] and p[:,1].max()<Y[-1]
 w=bilinear(W[t0:t1],x,y)
 m=w.mean(0);now=w[k-t0]
 return now,m,unit(now),unit(m),unit(w).mean(0)
def synthetic():
 a=np.array([[0.,2.],[0.,9.],[0.,3.]])
 assert np.array_equal(unit(a.mean(0)),unit(a).mean(0))
 b=np.array([[1.,0.],[-1.,0.]])
 assert np.array_equal(unit(b.mean(0)),unit(b).mean(0))
 assert np.allclose(rot(np.array([1.,0.])),[.93969262,.34202014])
 assert np.max(abs((.012*W).mean(0)-.012*W.mean(0)))<1e-13
 assert abs(distance(np.array([90.,0.]),np.array([90.,1.]))-111.19508)<1e-5
ztime=z['t']
synthetic()
names=['6h','normalize_mean','mean_normalized','both_monthly','base_monthly']
def step(p,t,k):
 xy=p.reshape(-1,2)
 w,m,u,h,g=winds(xy,k)
 def select(v):return v.reshape(p.shape)
 extra=np.stack([select(v)[i] for i,v in enumerate([u,h,g,h,g])])
 base=np.stack([select(v)[i] for i,v in enumerate([w,w,w,m,m])])
 vel=ocean(xy,t).reshape(p.shape)+.012*base+.10*rot(extra)
 deg=vel*(86400/111195.0802)
 deg[...,0]/=np.cos(np.radians(p[...,1]))
 return deg,.10*rot(np.stack([select(v)[0] for v in (u,h,g)]))
points=[];summary=[];history=[]
for sub in (1,2):
 dt=.25/sub
 p=np.broadcast_to(P,(5,31,2)).copy()
 acc=np.zeros((3,31,2))
 for i in range(460*sub):
  t=i*dt;k=i//sub
  v,_=step(p,t,k)
  v,c=step(p+dt/2*v,t+dt/2,k)
  p+=dt*v
  acc+=c*dt*86.4
  if sub==1:history.append(c)
  if (i+1)*dt not in (30,60,90,115):continue
  day=int((i+1)*dt)
  for j in range(31):
   points.append([6/sub,day,-P[j,1],*p[:,j,:].ravel(),*distance(p[0,j],p[1:,j]),*norm(acc[1:,j]-acc[0,j])])
  for mask,tag in [(np.ones(31,bool),'all'),(six,'six')]:
   def stats(a,b):
    a,b=a[mask],b[mask]
    return [round(float(np.median(a)),2),round(float(np.median(b)),2),int(sum(b<a))]
   row=[6/sub,day,tag,*stats(distance(p[0],p[1]),distance(p[0],p[2])),*stats(distance(p[0],p[3]),distance(p[0],p[4])),*stats(norm(acc[1]-acc[0]),norm(acc[2]-acc[0]))]
   summary.append(row)
   print(*row,flush=True)
def save(file,columns,rows):
 with open(file,'w',newline='') as f:
  w=csv.writer(f);w.writerow(columns);w.writerows(rows)
save('paths.csv',['step_hours','days','south']+[x+'_'+c for x in names for c in ['lon','lat']]+[x+'_km' for x in names[1:]]+['shared_normalize_mean_km','shared_mean_normalized_km'],points)
save('summary.csv',['step_hours','days','sites']+[prefix+'_'+suffix for prefix in ['base6h','basemonth','shared'] for suffix in ['normalize_mean_km','mean_normalized_km','n_closer']],summary)
save('shared.csv',['interval','south']+[x+'_'+c for x in names[:3] for c in ['u','v']],([i,-P[j,1],*c[:,j,:].ravel()] for i,c in enumerate(history) for j in range(31)))
