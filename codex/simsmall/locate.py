from geo import *
def candidates():
 ans=[]
 for q in read('components'):
  x,y=float(q['x']),float(q['y'])
  if any(g.inv(x,y,u,v)[2]<300 for _,u,v in ans):continue
  n='C'+str(1+len(ans));ans.append((n,x,y))
 return ans
def need(k,r):
 out=set()
 for n,x,y in candidates()+[("P7",94.8486212,-33.4097863)]:
  d=1500 if n in ['C3','C5','C6','C8']else 750
  a,b=r.xy(x-d/84000,y-d/109000);c,e=r.xy(x+d/84000,y+d/109000)
  out.update(j*r.cols+i for j in range(max(0,e//512),min(1+b//512,(r.h+511)//512))for i in range(max(0,a//512),min(1+c//512,r.cols)))
 return sorted(out)
