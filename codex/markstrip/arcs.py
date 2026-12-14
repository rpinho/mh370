from strips import *
from math import atan2,asin,sqrt,cos,sin,tau,hypot,radians
def unit(h):return complex(cos(h),sin(h))
def phase(z):return atan2(z.imag,z.real)
def tangent(p,h,q,g,r):
 best=None
 for s,t in [(1,1),(-1,-1),(1,-1),(-1,1)]:
  delta=q+t*r*1j*unit(g)-p-s*r*1j*unit(h)
  d=abs(delta);k=(t-s)*r
  if d<=abs(k):continue
  a=phase(delta)-asin(k/d)
  left=(s*(a-h))%tau;right=(t*(g-a))%tau
  straight=sqrt(d*d-k*k)
  plan=(r*(left+right)+straight,s*left,straight,t*right)
  best=plan if best is None else min(plan,best)
 assert best is not None
 return best
def optimize(lines,bearings,r):
 prev=[(0,0j,bearings[0],[])]
 for k,(a,b) in enumerate(lines+[(0j,0j)]):
  choices=[]
  for p,q in [(a,b),(b,a)] if a!=b else [(a,b)]:
   g=phase(q-p) if p!=q else bearings[1]
   def link(entry):
    cost,z,h,path=entry
    length,t1,ds,t2=tangent(z,h,p,g,r)
    return cost+length+abs(q-p),q,g,path+[[k,z.real,z.imag,h,t1,ds,t2,p.real,p.imag,g,q.real,q.imag]]
   choices.append(min(map(link,prev),key=lambda z:z[0]))
  prev=choices
 return prev[0][0],prev[0][3]
def run():
 sites=[patch(i)for i in range(10)]
 order=[9,8,7,6,5,4,0,1,2,3]
 tr=ship()
 loc=[tr[dt.datetime(2026,1,20,19)],*[sites[j][0]for j in order],tr[dt.datetime(2026,1,23,12)]]
 legs=[G.inv(*p,*q)for p,q in zip(loc,loc[1:])]
 transit=sum(t[2]for t in legs)/1852/3.665
 budget=65-3-transit
 with open('paths.csv','w') as pf,open('results.csv','w')as rf:
  P=csv.writer(pf,lineterminator='\n');W=csv.writer(rf,lineterminator='\n')
  P.writerow('outer buffer views r mode site idx x y heading turn1 straight turn2 ax ay lineheading bx by'.split())
  W.writerow('outer buffer views r mode count km line_km hours extra_min_per_line margin_h'.split())
  for outer,pad,views in itertools.product([100,160,240],[0,50,100,200],[1,2]):
   data=[]
   for k in order:
    pr=sites[k][1]
    data.append([(complex(*pr(a,b)),complex(*pr(c,d))) for i,j,a,b,c,d,z in layout(sites[k],outer,pad,views)])
   n=sum(map(len,data));length=sum(abs(a-b)for ls in data for a,b in ls)
   for r in [25,50,100,200]:
    for mode in ['north','linked']:
     total=0
     for m,k in enumerate(order):
      hd=[radians(90-v)for v in [legs[m][1]+180,legs[m+1][0]]]if mode=='linked' else [tau/4]*2
      size,seq=optimize(data[m],hd,r)
      total+=size
      if outer==160 and pad==50 and mode=='linked':
       for row in seq:P.writerow([outer,pad,views,r,mode,k,*row])
     for extra in (0,2,5):
      duration=total/5556+extra*n/60
      W.writerow([outer,pad,views,r,mode,n,round(total/1000,5),round(length/1000,5),round(duration,5),extra,round(budget-duration,5)])
if __name__=='__main__':run()
