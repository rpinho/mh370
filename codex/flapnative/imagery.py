import trajectory as H
from compare import *
from native import fields
import os
os.environ['FIELD_TABLE']='first.csv'
old=H.c
points=read('points')
p=np.array([[float(x['lon']),float(x['lat'])]for x in points]);assert len(p)==12 and points[0]['name']=='FD0078'
target=next(i for i,r in enumerate(H.obs)if r['id']=='PHR4_19')
assert sum(H.level==5)==12
ids=np.flatnonzero(H.level==5)
co=H.coords[ids]
def model(idx):
 if idx==0:return old
 dx,ds=[(4,3),(4,1),(1,3),(1,1)][idx-1]
 f=fields(Path('../validated'),1,dx,ds)
 # Subset ocean with margin, exact grid definition.
 y=f.y0+np.arange(f.ny)*f.dy;x=f.x0+np.arange(f.nx)*f.dx
 a=(y>=-41)&(y<=-29);b=(x>=84)&(x<=101)
 uv=f.values[:,a][:,:,b,:].astype(float)
 assert np.isfinite(uv).all()
 return H.RegularGridInterpolator((24*f.tx,y[a],x[b]),uv)
def fixture():
 rng=np.random.default_rng(938)
 x=rng.uniform([89,-36],[93,-33],(4096,2))
 H.c=lambda inputs:np.zeros((len(inputs),2))
 assert np.array_equal(H.run(x,np.zeros(len(x)),t1=5),x)
 H.c=lambda inputs:np.tile([.25,0],(len(inputs),1))
 q=H.run(x,np.zeros(len(x)),t1=5)
 y=np.radians(x[:,1]);r=6378137*np.cos(y)/np.sqrt(1-.00669437999014*np.sin(y)**2)
 assert max(abs(np.radians(q[:,0]-x[:,0])*r-4200))<1e-6
 assert sum(dist(q,x[rng.permutation(len(x))])<5)<20
 print('4096 stationary and 4096 eastward fixtures passed')
def main():
 fixture();allrows=[];extra=[];controls=[]
 rng=np.random.default_rng(67418)
 launch=np.stack(G.fwd(*np.tile(p[0],(4096,1)).T,rng.uniform(-180,180,4096),25e3*np.sqrt(rng.random(4096)))[:2],axis=1)
 for k,label in enumerate(['previous','coarse','daily','spatial','native']):
  H.c=model(k)
  a=np.repeat(p,3,axis=0);f=np.tile([0,.012,.03],12)
  xy=H.run(a,f);fine=H.run(a,f,dt=.5)
  d=dist(xy[:,None],co[None,:]);obj=dist(xy,H.coords[target])
  assert np.isfinite(d).all()
  if k==0:
   expected=np.array([float(r['nearest_best_km'])for r in read('overlap')[:36]])
   assert max(abs(d.min(1)-expected))<.000051 and abs(obj[1]-.754094)<.00001
  for i in range(36):
   j=d[i].argmin()
   allrows.append(dict(grid=label,name=points[i//3]['name'],wind=f[i],lon=round(xy[i,0],7),lat=round(xy[i,1],7),object19=round(obj[i],6),best=H.obs[ids[j]]['id'],min_km=round(d[i,j],6),step_km=round(float(dist(xy[i],fine[i])),6)))
  print(label,'FD',obj[1],'min of 36',d.min(),'maxstep',max(dist(xy,fine)),flush=True)
  for shift in [-2,0,2]:
   f2=np.array([.011,.012,.013]);q=H.run(np.tile(p[0],(3,1)),f2,t1=H.end+shift)
   for frac,x in zip(f2,q):
    extra.append(dict(grid=label,shift=shift,wind=frac,miss=round(float(dist(x,H.coords[target])),5)))
  q=H.run(launch,np.full(len(launch),.012))
  d=dist(q[:,None],co[None,:])
  fixed=dist(q,H.coords[target])
  controls.append(dict(grid=label,launches=len(q),under754m=(fixed<=.754094).sum(),any754m=(d.min(1)<=.754094).sum(),under10km=(fixed<=10).sum(),any10km=(d.min(1)<=10).sum(),median=med(fixed)))
 output('imagery',allrows);output('imagery_stress',extra);output('imagery_controls',controls)
if __name__=='__main__':main()
