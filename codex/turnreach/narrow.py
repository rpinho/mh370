import numpy as np,csv
from audit import p,q,rows,stamp,write,Geod
import audit
R=3.665*1.852
S=3*1.852
def radius(a,b,u,m,x):
 # t measured in hours from interval start. y= x hours after segment begins.
 before=u*x-(u-S)*np.minimum(x,m)
 after=u*(.5-x)
 return np.maximum(a-before,b-after)
def lower(a,b,u,m):
 # Minimum distance bound is at intersection of monotone cones.
 # For intervals touching ship start, insufficient prior fixes relax rather than remove candidates.
 c=(a-b+.5*u)/(S+u)
 x=np.where(c<=m,c,(a-b+.5*u+(u-S)*m)/(2*u))
 x=np.clip(x,0,.5)
 return radius(a,b,u,m,x),x
def narrow(D,u,L,m,over):
 low,x=lower(D[:,:-1],D[:,1:],u,m)
 rec=[]
 # Each cone minimum is also optimal including time price ±R outside slow region.
 # During slow segment S<R, so only use time-uncoupled lower bound here.
 for gap in range(1,2*L+1):
  lb=low[:,:-gap]+low[:,gap:]-(min(L,(gap+1)/2)-over)*R
  for i,a in zip(*np.where(lb<1e-9)):
   b=a+gap;rec.append((i,a,b,-lb[i,a]))
 return rec
def timed(D,i,a,b,u,m,L,over):
 # Split at cap changes and cone crossings, then all vertices of the feasible region.
 def knots(j):
  x=lower(D[i,j],D[i,j+1],u,m)[1]
  return [0,.5,m,float(x)]
 A=knots(a);B=knots(b)
 life=L-(b-a)/2
 pairs=[(x,y) for x in A for y in B if y-x<=life+1e-10]
 if life==0:pairs.extend((v,v) for v in A+B)
 x,y=np.array(pairs).T
 return np.max(((b-a)/2+y-x-over)*R-radius(D[i,a],D[i,a+1],u,m,x)-radius(D[i,b],D[i,b+1],u,m,y))
