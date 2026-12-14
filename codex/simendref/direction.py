from refine import *
from witness import resolve, margins
def scan(k,m):
 p=dict(data())[k]
 T,v0,v1,q0,q1,d0,d1=screen(k,p,m,'hermite')
 valid=(d0>6000)
 phases=np.unique(T[valid,0])
 where=[]
 for sign in [1,-1]:
  for tau in np.array_split(phases,len(phases)//400+1):
   if not len(tau):continue
   t=np.repeat(tau,180);theta=np.tile(np.arange(0.,360.,2.),len(tau))
   result=resolve(p,t,m,theta,'hermite',10800.,145.,0,sign)
   for cal in ('A','both'):
    clk,hz,*_=margins(result,cal)
    combined=np.maximum(clk,hz)
    idx=combined.argmin()
    where.append([cal,sign,t[idx],theta[idx],clk[idx],hz[idx],combined[idx],*result[:,:,idx].ravel()])
 if where:
  for cal in ['A','both']:print(k,m,cal,np.round(min((r for r in where if r[0]==cal),key=lambda q:q[6])[1:],3))
if __name__=='__main__':
 for k in [4,5,10]:
  for m in ['s1','pch']:scan(k,m)
