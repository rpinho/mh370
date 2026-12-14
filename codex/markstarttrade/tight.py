import sys
sys.path.insert(0,'../../markkinbound/src')
from optimize import *
from scipy.sparse import coo_matrix
from pathlib import Path
H=heights()
def calc(E,J):
 D,C=frequencies(6,'hermite','linear')
 m=64
 nodes=sorted(set(Q(i,m)for i in range(298*m,317*m+1))|set(T))
 n=len(nodes);cost=np.zeros(n*3)
 for c,t in zip(C,T):cost[3*nodes.index(t)+1]=-float(c)
 A=[];ineq=[];rhs=[];bd=[]
 for i,t in enumerate(nodes):
  if t.denominator==1:
   a=float(H[int(t)]-H[303]+70*(t-303));b=float(Q(E)*Q('.3048'))
   bd.append((a-b,a+b))
  else:bd.append((None,None))
  bd.extend([(None,None),(-6,6)])
  if i+1==n:break
  dt=float(nodes[i+1]-t)
  for k,row in enumerate([[1,dt,dt*dt/3,-1,0,dt*dt/6],[0,1,dt/2,0,-1,dt/2]]):
   A.extend((2*i+k,3*i+j,1024*v)for j,v in enumerate(row) if v)
  for sign in [1,-1]:
   ineq.extend([(len(rhs),3*i+2,sign),(len(rhs),3*i+5,-sign)]);rhs.append(dt*float(J))
 def mat(l):
  i,j,x=zip(*l);return coo_matrix((x,(i,j)),shape=(2*n-2,3*n)).tocsr()
 r=linprog(cost,A_eq=mat(A),b_eq=np.zeros(n*2-2),A_ub=mat(ineq),b_ub=rhs,bounds=bd,method='highs-ds',options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
 assert r.success
 w=-r.lower.marginals-r.upper.marginals
 L={k:rat(w[3*nodes.index(k)]) for k in epochs}
 M={t:rat(w[3*i+2]) for i,t in enumerate(nodes)if abs(w[3*i+2])>1e-11}
 fix(C,L,M)
 rec=dict(cap=6,ep1='hermite',ep2='linear',halfwidth=E,mesh=m,peak=str(J),heights={str(t):str(q)for t,q in L.items()},accels={str(t):str(q)for t,q in M.items()})
 old,b,k=check(rec,H)
 bound=D+6-b-J*k
 # Independently integrate each piece by quadratic root splitting and Simpson's rule.
 def area(grid):
  v=0.
  for x,y,a,l,z in cells(C,L,M,grid):
   a,l,z=map(float,(a,l,z))
   u=a-2*l+z;h=2*(l-a)
   knots=[0.,1.]
   for r in np.roots([u,h,a]):
    if np.isreal(r) and 0<r.real<1:knots.append(float(r.real))
   knots.sort()
   def f(t):return (u*t+h)*t+a
   v+=float(y-x)*sum(abs(f(i)+4*f((i+j)/2)+f(j))*(j-i)/6 for i,j in zip(knots,knots[1:]))
  return v
 v=min(area(0),area(m))
 assert v<=float(k)+1e-10 and float(k)-v<.00001
 return rec,bound
records=[]
with open('refined.csv','w') as out:
 writer=csv.writer(out,lineterminator='\n');writer.writerow(['width','J','initial','lower','upper','gap'])
 for r in csv.DictReader(open('results.csv')):
  if r['mesh']!='64':continue
  rec,bound=calc(r['ft'],Q(r['peak']))
  lo=max(int(bound*1000000)/1e6,float(r['lower']))
  hi=float(r['upper'])
  assert lo<=hi
  writer.writerow([r['ft'],r['peak'],r['lower'],lo,hi,round(hi-lo,7)])
  records.append(rec)
Path('duals.json').write_text(json.dumps(records,indent=1)+'\n')
