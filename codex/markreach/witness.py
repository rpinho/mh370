from route import *
from scipy.optimize import brentq
pts=np.array([[float(r['longitude']),float(r['latitude'])]for r in csv.DictReader(open('centroids.csv'))])
D=distance(pts,pts,G);T,order=dp(D)
rows=next(rows for k,rows in datasets()if k=='phase3')
p=np.array([r[1:]for r in rows])
def nm(a,b):return G.inv(*a,*b)[2]/1852
def via(i,target,cap,slow):
 # Forward geodesic from the first fix towards the target. Can deliberately wait at endpoint for handling.
 a,b=p[i:i+2]
 az,_,L=G.inv(*a,*target)
 def Q(d):return G.fwd(*a,az,d*1852)[:2]
 time=lambda d:(d+nm(Q(d),b))/cap+slow
 if time(0)>1:return None
 d=brentq(lambda d:time(d)-.9999999,0,min(cap,L/1852))
 point=Q(d)
 first=nm(a,point)/cap+slow;last=nm(point,b)/cap
 assert first+last<=1 and abs(first+last-1)<1e-6
 return nm(point,target),i+first,point
for cap in [15,20]:
 assert max(nm(a,b) for a,b in zip(p,p[1:]))<cap
 for minutes in [0,5,10,15,20,30]:
  best=(-1e9,)
  for i in range(495,501):
   for j in range(i+63,i+66):
    A=[via(i,t,cap,minutes/60)for t in pts]
    B=[via(j,t,cap,minutes/60)for t in pts]
    for x,y in itertools.permutations(range(len(pts)),2):
     if not A[x] or not B[y]:continue
     l,s,m=A[x];r,t,n=B[y]
     if t-s>65:continue
     path=order(x,y)
     full=[m]+[pts[u]for u in path]+[n]
     total=sum(nm(a,b)for a,b in zip(full,full[1:]))
     assert abs(l+T[x,y]+r-total)<1e-7
     spare=(t-s-3-total/3.665)/10
     if spare>best[0]:best=(spare,s,t,total,path)
  if len(best)>1:print(cap,minutes,'h/site',round(best[0],6),'start/end hours',round(best[1],6),round(best[2],6),'nm',round(best[3],6),best[4])
