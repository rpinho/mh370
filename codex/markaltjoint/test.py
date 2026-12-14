from pathlib import Path
import sys,zipfile,csv
sys.path.insert(0,'../../markradio15/src')
from fields import exact,rotate,terms,margins,frame,state,vec,ideal,ground,unit,norm,uplink,dn,C
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from scipy.interpolate import PchipInterpolator
from pyproj import Geod
geo=Geod(ellps="WGS84")
def integrate(h,v,a,p,q,d):
 return h+v*d+a*d*d/2+d**3*(3*p+q)/24,v+a*d+d*d*(2*p+q)/6,a+(p+q)*d/2
def controls():
 rng=np.random.default_rng(51837);n=4096
 h,v,a,p,q,d=rng.uniform(-10,10,(6,n))
 d=np.abs(d)/10
 y=integrate(h,v,a,p,q,d)
 alpha=np.array([.5-np.sqrt(1/12),.5+np.sqrt(1/12)])[:,None]
 jerk=(1-alpha)*p+alpha*q
 z=[h+v*d+a*d**2/2,v+a*d,a]
 for i in range(3):z[i]+=np.mean(jerk*((1-alpha)*d)**(2-i),axis=0)*d/[2,1,1][i]
 assert np.max(abs(np.array(z)-y))<1e-10
 e=rng.uniform(-27.95,17.95,(n,2))
 warm=rng.uniform(17,130,(n,1));drop=rng.uniform(0,6,(n,1))
 signal=[182,-2]-e-warm-drop*[1,0]
 def test(F):
  l=np.array([164,-20])-F;r=np.array([210,26])-F
  return np.maximum(17,np.maximum(l[:,0]-6,l[:,1]))<=np.minimum(130,r.min(1))
 assert test(signal).all() and not test(signal[:,::-1]).any()
 j=test(np.column_stack([signal[:,0],rng.permutation(signal[:,1])]))
 assert (~j).sum()==1381 and (~j).sum()<1500
 print('FAILED specificity check, cannot use for location inference')
 def slow(x,y):
  # Eliminate common shift by interval overlap.
  left=max(17,-20-y);right=min(130,26-y)
  return left<=right and max(left,164-x-6)<=min(right,210-x)
 # Repeat with retained explicit pairs
 shuffled=np.column_stack([signal[:,0],rng.permutation(signal[:,1])])
 for a in (signal,shuffled,signal[:,::-1]):
  assert np.array_equal([slow(x,y)for x,y in a],test(a))
 assert not test(signal+np.array([150.,0.])).any()
 print("independent interval check, disjoint support control and reversal passed")
 print(n,'quadratures and injections, all reversed rejected; shuffled rejects',(~j).sum())
controls()
T=np.array([303.5,311.527]);site=(92.4070625,-35.8235625)
with zipfile.ZipFile('../../markradio15/src/boeing.zip')as z:
 p=np.loadtxt(z.open('Case 04.csv'),delimiter=',',skiprows=1)[:,1:]*[1852.,1852.,.3048]
end=np.loadtxt('../../markaltcontinue/src/trajectory.csv',delimiter=',',skiprows=1)[-1,1:3]
f=PchipInterpolator(np.arange(len(p)),p)
pos=rotate(f(T)-np.r_[p[-1,:2]+end,0],145)
vel=rotate(f(T,1),145)
loc=[geo.fwd(*site,np.degrees(np.arctan2(x,y)),np.hypot(x,y))[:2] for x,y,h in pos]
eps=['hermite','linear']
def direct(h,v):
 out=[]
 for ep in eps:
  for j,(x,y) in enumerate(loc):
   S,V=state(-30.584+8.027*j,ep)
   u=unit(S-vec(x,y,h[j]))
   r=unit(ideal-vec(x,y,0))
   f=frame(x,y)
   earth=np.r_[vel[j,:2],v[j]]@f
   hz=112+uplink*(u@(earth-V)-r@(vel[j,:2]@f[:2]))-dn*V@unit(S-ground)
   us=(norm(S-vec(x,y,h[j]))+norm(S-ground))*2.e6/C-495679
   out.append([us,hz])
 return np.reshape(out,(2,2,2))
prior=direct(pos[:,2],vel[:,2])
err=[182,-2]-prior[:,:,1]-[79.2,69.3]
assert np.max(abs(err.ravel()-np.loadtxt('../../markaltcontinue/src/altered.csv',delimiter=',',skiprows=1)[0,-4:]))<1e-5
print('prior errors',err)
def run(n,width,mode,cap):
 grid=np.unique(np.r_[np.arange(298,317,1/n),T,317.]);nt=len(grid)
 count=4*nt+3
 bounds=[(None,None)]*count
 eq=[];ub=[];rhs=[]
 def add(row,b):
  ub.extend((len(rhs),j,a)for j,a in row);rhs.append(b)
 def mat(rows,m):
  i,j,x=zip(*rows)
  return coo_matrix((x,(i,j)),shape=(m,count)).tocsr()
 for i,d in enumerate(np.diff(grid)):
  k=4*i
  for r,coeff in enumerate([[1,d,d*d/2,d**3/8,d**3/24],[0,1,d,d*d/3,d*d/6],[0,0,1,d/2,d/2]]):
   eq.append((3*i+r,k+4+r,1))
   eq.extend((3*i+r,k+l,-z)for l,z in zip([0,1,2,3,7],coeff))
  for s in [-1,1]:add([(k+2,s),(k+3,s*d/2)],cap-.0001)
 for i,t in enumerate(grid):
  if t==int(t):
   residual=p[int(t),2]-p[303,2]+70*(t-303)
   bounds[4*i]=(residual-width*.3048,residual+width*.3048)
  bounds[4*i+2]=(-cap+.0001,cap-.0001)
  for s in [-1,1]:add([(4*i+3,s),(count-1,-1)],0)
 bounds[-3]=(17,130);bounds[-2]=(0,0 if mode=='shared' else 6)
 if mode!='baseline':
  low,high=(-12.95,12.95) if mode=='tight' else (-27.95,17.95)
  for ep in eps:
   for j,idx in enumerate(np.searchsorted(grid,T)):
    _,base,c=terms(*loc[j],pos[j,2],j,ep)
    intercept=base+c[:2]@vel[j,:2]-70*c[2]
    for sign in [-1,1]:
     b=sign*([182,-2][j]-intercept)+(-low if sign==1 else high)
     add([(4*idx+1,c[2]*sign),(count-3,sign),(count-2,(1-j)*sign)],b)
 cost=np.zeros(count);cost[-1]=1
 A=mat(eq,(nt-1)*3)
 result=linprog(cost,A_ub=mat(ub,len(rhs)),b_ub=rhs,A_eq=A*4096,b_eq=np.zeros(A.shape[0]),bounds=bounds,method='highs-ds',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
 if not result.success:
  assert result.status==2
  return None
 Y=result.x[:-3].reshape(-1,4)
 t=grid-grid[0];dt=np.diff(grid)
 iterated=[Y[0,:3]]
 for i,d in enumerate(dt):
  iterated.append(integrate(*iterated[-1],Y[i,3],Y[i+1,3],d))
 assert np.max(abs(Y[:,:3]-iterated))<1e-5
 h=Y[:,0]+p[303,2]-70*(grid-303);v=Y[:,1]-70
 assert max(abs(h[np.searchsorted(grid,np.arange(298,318))]-p[298:318,2]))/.3048<width+1e-6
 assert max(abs(np.r_[Y[:,2],Y[:-1,2]+Y[:-1,3]*dt/2]))<cap
 idx=np.searchsorted(grid,T)
 bfo=direct(h[idx],v[idx])
 poses=pos.copy();motions=vel.copy();poses[:,2]=h[idx];motions[:,2]=v[idx]
 for j,ep in enumerate(eps):
  other=exact(*site,poses[None],motions[None],ep)[:,0,:]
  assert abs(other.T-bfo[j]).max()<1e-6
 z=abs(margins(bfo[:,:,0])).max()
 warm,delta,peak=result.x[-3:]
 errors=[182,-2]-bfo[:,:,1]-[warm+delta,warm]
 if mode!='baseline':
  assert errors.min()>low-.05 and errors.max()<high+.05 and z<1
 if n==32:
  np.savetxt(f'{mode}_{width}_{cap}.csv',np.column_stack([grid,h,v,Y[:,2:]]),fmt='%.12g',delimiter=',',header='time,height,v,a,jerk',comments='')
 return np.round([peak,warm,delta,z,errors.min(),errors.max(),v[idx[0]],v[idx[1]]],7)
with open('fits.csv','w')as g:
 w=csv.writer(g);w.writerow('n width mode cap status peak common extra timing err_min err_max v1 v2'.split())
 for n in [8,16,32]:
  for width in [0,.499]:
   for mode in ['baseline','broad','shared','tight']:
    for cap in [6,8]:
     result=run(n,width,mode,cap)
     w.writerow([n,width,mode,cap]+(['infeasible']+['']*8 if result is None else ['witness',*result]))
     if result is not None:break
