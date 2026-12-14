import numpy as np,csv
from scipy.optimize import linprog
from pyproj import Geod
from narrow import lower,timed,R,S,p,q,narrow
import audit
def lp(D,i,a,b,u,m,L,over):
 # Unknown offsets x,y hours and distances dl,dr.
 # Event time x has allowed ship travel prior to event equal to
 # max(3*x,v*x-(v-3)*m). Split the optimization into linear regimes.
 best=-np.inf
 for x in [0,1]:
  for y in [0,1]:
   A=[[-1,1,0,0],[-(u if x else S),0,-1,0],[u,0,-1,0],
      [0,-(u if y else S),0,-1],[0,u,0,-1]]
   rhs=[L-(b-a)/2,-D[i,a]-x*m*(u-S),u/2-D[i,a+1],-D[i,b]-y*m*(u-S),u/2-D[i,b+1]]
   res=linprog([R,-R,1,1],A_ub=A,b_ub=rhs,bounds=[(m,.5)if x else(0,m),(m,.5)if y else(0,m),(0,None),(0,None)])
   if res.success:best=max(best,((b-a)/2-over)*R-res.fun)
 return best
def check_file(name):
 count=0
 for r in csv.DictReader(open(name+'.csv')):
  g=Geod(ellps='WGS84')if r['earth']=='WGS84'else Geod(a=6371008.8,f=0)
  def distance(a,b):return g.inv(*a,*b)[2]/1000
  u=float(r['ship_kmh']);m=int(r['handling_min'])/60
  ts=[];ds=[]
  for e in ['launch','pickup']:
   j=int(r[e+'_fix']);x=float(r[e+'_offset_s'])/3600
   pt=float(r[e+'_lon']),float(r[e+'_lat'])
   assert distance(p[j-1],p[j])<=u*.5-(u-S)*max(m-x,0)+1e-7
   assert distance(p[j],pt)<=min(x,m)*S+u*max(x-m,0)+1e-7
   assert distance(pt,p[j+1])<=(.5-x)*u+1e-7
   ts.append(j/2+x);ds.append(distance(pt,q[int(r['row'])]))
  assert ts[1]-ts[0]<=float(r['life'])+1e-8
  margin=(ts[1]-ts[0]-float(r['overhead_h']))*R-sum(ds)
  assert margin>=0 and abs(margin-float(r['spare_km']))<1e-6
  count+=1
 return count
def lab():
 rng=np.random.default_rng(8164)
 x=rng.uniform(190,330,8192);u=rng.uniform(18,50,8192);m=rng.uniform(0,.5,8192);y=x+rng.uniform(-8,8,8192)
 floor,j=lower(x,y,u,m)
 assert np.any(j==.5)  # crossover beyond cell must be clamped
 t=rng.uniform(0,.5,len(x))
 assert np.all(floor<=np.maximum(x-u*t+(u-S)*np.minimum(m,t),y-u*(.5-t))+1e-9)
 for i in range(48):
  z=rng.uniform(210,270,(1,154));z[0,1]=z[0,0]+rng.uniform(-5,5)
  a=0;b=151+i%2;z[0,b+1]=z[0,b]+rng.uniform(-5,5)
  assert abs(timed(z,0,a,b,u[i],m[i],76,9)-lp(z,0,a,b,u[i],m[i],76,9))<1e-7
 print('8192 cone tests, including clamped crossing, and 48 LP comparisons passed')
if __name__=='__main__':
 lab()
 for earth,audit.g in [('WGS84',Geod(ellps='WGS84')),('sphere',Geod(a=6371008.8,f=0))]:
  D=audit.dist(q[:,None],p)
  for L,over,m,i in [(76,9,0,374),(65,0,5,403)]:
   z=narrow(D,50,L,m/60,over)
   values=[]
   for k,a,b,_ in z:
    if k==i:
     w=lp(D,i,a,b,50,m/60,L,over)
     assert abs(w-timed(D,i,a,b,50,m/60,L,over))<1e-7
     values.append(w)
   print(earth,L,m,i,'LP upper bound for previously unresolved pairs',round(max(values),6))
   assert max(values)<0
 for name in ['offgrid','extra']:print(name,'verified witness count',check_file(name))
