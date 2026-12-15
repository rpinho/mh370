from check import *
import heapq
z=np.load('global5.npz');m=np.unpackbits(z['ok'],count=int(z['cols']),axis=-1).astype(bool);i,j=z['i'],z['j']
assert not m[0].any() and not m[-1].any() and not m[:,0].any() and not m[:,-1].any()
assert components(~m,i,j,1)==(1,12,['NESW'])
X,Y,S=map(float,[z['X'],z['Y'],z['s']])
for name in ['depth','back']:
 x,y,s,a,p=load(name)
 t,u=Transformer.from_crs(4326,3857,always_xy=True).transform(*p.T)
 assert np.array_equal((t-X)//S,i) and np.array_equal((Y-u)//S,j)
 v,h=np.where(a)
 for r in [0.00001,0.99999]:
  for c in [0.00001,0.99999]:
   b=((x-X+(h+c)*s)//S).astype(int);e=((Y-y+(v+r)*s)//S).astype(int)
   assert m[e,b].all()
 print(name,'local positive pixels conservatively marked',len(v))
def find(start,goal=None):
 def score(x,y):
  if goal:return abs(x-goal[0])+abs(y-goal[1])
  return min(x,y,m.shape[0]-1-y,m.shape[1]-1-x)
 q=[(score(*start),0,start)];seen={}
 parent={start:None};cost={start:0}
 while q:
  a,b,t=heapq.heappop(q)
  if t in seen:continue
  seen[t]=1
  x,y=t
  if score(x,y)==0:
   path=[]
   while t is not None:path.append(t);t=parent[t]
   p=np.array(path[::-1])
   assert p.min()>=0 and (abs(np.diff(p,axis=0)).sum(1)==1).all() and not m[p[:,1],p[:,0]].any()
   assert tuple(p[0])==start
   return p
  assert min(x,y)>0 and x+1<m.shape[1]and y+1<m.shape[0]
  for h,k in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)):
   if (h,k)in seen or m[k,h] or cost.get((h,k),1e12)<=b+1:continue
   cost[h,k]=b+1;parent[h,k]=(x,y);heapq.heappush(q,(score(h,k)+b+1,b+1,(h,k)))
 raise ValueError
starts=list(zip(map(int,i),map(int,j)))
p=find(starts[0])
print('path to perimeter',p[0],p[-1],len(p)-1,'moves')
print('other routes to first',[len(find(b,starts[0]))-1 for b in starts[1:]])
np.savetxt('walk.csv',p,fmt='%d',delimiter=',',header='column,row',comments='')
