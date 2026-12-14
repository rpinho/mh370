from route import *
from scipy.optimize import minimize_scalar
pts=np.array([[float(r['longitude']),float(r['latitude'])]for r in csv.DictReader(open('centroids.csv'))])
D=distance(pts,pts,G);T,order=dp(D)
rows=next(rows for k,rows in datasets()if k=='phase3')
p=np.array([r[1:]for r in rows])
R=distance(p,pts,G)
def calc(v,err):
 i,j=np.triu_indices(len(p)-1);u=j-i
 q=(u>=32)&(u<=66);i,j,u=i[q],j[q],u[q]
 def budget(steps,i,j):
  a=i//steps;b=j//steps;s=(i%steps)/steps;t=(j%steps)/steps
  def lower(k,frac):
   return np.maximum(0,np.maximum(R[k]-v*(frac+1/steps)[:,None],R[k+1]-v*(1-frac)[:,None])-err)
  L=lower(a,s);M=lower(b,t)
  h=np.minimum(65,b+t+1/steps-a-s)
  y=(L[:,:,None]+T[None,:,:]+M[:,None,:]).min(axis=(1,2))
  return (h-3-y/3.665)/10
 for dep in range(13):
  steps=2**dep
  upper=budget(steps,i,j)
  k=upper.argmax();best=upper[k]
  print('cap',v,'uncertainty',err,'steps',steps,len(i),'upper',round(best,7),'times',round(i[k]/steps,6),round(j[k]/steps,6))
  if best<3:return
  # Refine any parent box still permitting at least the target.
  keep=upper>=3
  if sum(keep)>20000:break
  i=np.repeat(i[keep]*2,4)+np.tile([0,1,0,1],sum(keep))
  j=np.repeat(j[keep]*2,4)+np.tile([0,0,1,1],sum(keep))
  sel=(j-i-1)<=65*steps*2
  i,j=i[sel],j[sel]
for v in (15,20):
 for err in (0,.3/1.852):calc(v,err)
