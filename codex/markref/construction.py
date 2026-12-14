from sharp import *
def best(A,B,S,a=None,m=0,clock=0,sign=-1,angle=0):
 V=15;tau=0 if a is None else V*1852/3600/a/3600
 def seconds(d):
  if tau==0:return d/V
  return math.sqrt(2*d*tau/V) if d<V*tau/2 else d/V+tau/2
 direct=G.inv(*A,*S)[0]
 def point(d):
  return np.array(G.fwd(*A,direct+angle,d*1852)[:2])
 def leg(d):
  P=point(d)
  da=d-m/1852;db=float(dist(B,P))-m/1852
  t=seconds(da)+1/3-clock/3600;t2=seconds(db)-clock/3600
  return t,t2,da,db
 d=brentq(lambda d:sum(leg(d)[:2])-1,1,10)
 P=point(d)
 t,t2,da,db=leg(d)
 assert abs(t+t2-1)<1e-10
 assert min(da,db)>=V*tau/2
 def move(X):
  return np.array(G.fwd(*X,G.inv(*X,*P)[0],m)[:2])
 A2,B2=move(A),move(B)
 assert abs(float(dist(A2,P))-da)<1e-9 and abs(float(dist(B2,P))-db)<1e-9
 return sign*t-float(dist(S,P))/U,t,P,A2,B2
def trial(x,T,orders,a,m,clock,optimized):
 def event(i,goal,sign):
  def go(angle):return best(x[i],x[i+1],marks[goal],a,m,clock,sign,angle)
  from scipy.optimize import minimize_scalar
  if optimized:
   fit=minimize_scalar(lambda angle:-go(angle)[0],bounds=(-25,25),method='bounded')
   return go(fit.x)
  return go(0.)
 _,t,P,A,B=event(497,9,-1)
 _,u,Q,C,D=event(562,3,1)
 path=np.vstack([P,marks[orders[9,3]],Q])
 length=dist(path[:-1],path[1:]).sum()
 h=65+u-t
 assert h<=65
 assert min(t,u)>1/3+clock/3600 and max(t,u)<1-clock/3600
 # Check relaxed scalar-speed continuity throughout all surrounding intervals.
 positions=x.copy();positions[[497,498,562,563]]=[A,B,C,D]
 deltas=np.array([0]*len(x),float)
 deltas[[497,498,562,563]]=np.array([-1,1,-1,1])*clock/3600
 speed=15
 tau=0 if a is None else 15*1852/3600/a/3600
 neighbors=[496,498,561,563]
 trips=dist(positions[:-1],positions[1:])
 for i,d in enumerate(trips):
  if i in (497,562):continue
  if i in neighbors:
   assert speed*tau/2<d<speed*(1+np.diff(deltas)[i]-tau/2)
  else:
   assert d<=speed*(1-tau)
 return [a,m,clock,optimized,round(t+497,8),round(u+562,8),round(length,8),round(60*(h-33-length/U),7)]
if __name__=='__main__':
 x=get('J')[1]
 T,orders=allroutes(marks)
 for a,m,clock in [(None,0,0),(.1,0,0),(.1,100,0),(.1,150,0),(.1,140,0),(.1,143,0),(.1,144,0),(.1,0,18),(.1,0,19),(.1,0,20),(.2,0,0)]:
  for opt in (False,True):
   row=trial(x,T,orders,a,m,clock,opt)
   print(*row)
   if m==144 and opt:assert row[-1]>.008
   if clock==19 and opt:assert row[-1]>.05
   if a==.1 and m==clock==0 and opt:assert -2.59<row[-1]<-2.57
 # Moving both complete detours by the full 300m can conflict with scalar speed limits in an adjacent hour.
 try:trial(x,T,orders,.1,300,0,False)
 except AssertionError:pass
 else:raise AssertionError('Failed to notice adjacent acceleration requirement')

