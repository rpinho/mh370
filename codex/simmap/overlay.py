from visual import *
from project import *
def check(x,y,i,j,ep,resolution=10):
 # aggregate in sectors by lat, lon, with exact radial bound to representative
 u,v=x[i,j],y[i,j]
 cellslice=(np.floor(u*111/resolution)*100000+np.floor(-v*111/resolution)).astype(int)
 out=[]
 for label in np.unique(cellslice):
  ids=np.flatnonzero(cellslice==label)
  X,Y=(u[ids].max()+u[ids].min())/2,(v[ids].max()+v[ids].min())/2
  pad=g.inv(*np.broadcast_arrays(X,Y,u[ids],v[ids]))[-1].max()+1
  m,ok=necessary((X,Y),ep,tail=2000,pad=pad)
  q=m[ok,:];tag=np.min(q,axis=0)
  out.append((ids,tag,pad))
 return out
def overlay(shift):
 D=dict(np.load('display.npz'));a,o,_,_=geometry()
 x,y,t,r=layout(shift=shift);pos=view(D,x.ravel(),y.ravel()).any(1).reshape(x.shape)
 p=np.stack([x*96,y*112],-1);tree=cKDTree(p[pos])
 i,j=np.where(~pos);d=tree.query(p[i,j])[0]
 mask=(d>1)&~inside(o,x[i,j],y[i,j])
 print('all blanks with no later',sum(mask))
 ix,jx=i[mask],j[mask]
 for ep in ['hermite','linear']:
  for step in [10,3,1,.5]:
   vals=check(x,y,ix,jx,ep,step)
   tags=np.zeros((len(ix),2))
   for ids,tag,pad in vals:tags[ids]=tag
   print('disks',shift,ep,step,len(vals),len(ix),tags.min(0),(tags<=1).sum(0),flush=True)
   if tags[:,1].min()>1:break
  assert tags[:,1].min()>1
if __name__=='__main__':overlay(0);overlay(.5)
