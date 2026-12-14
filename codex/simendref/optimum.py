from witness import *
from scipy.optimize import differential_evolution
def run():
 k=4;p=dict(data())[4]
 records=[]
 for ep in ['linear','hermite']:
  for m in ['s1','s2','s4','pch','cub']:
   for shift in [-500,0]:
    def obj(X,report=False):
     t,angle,az=X
     a=resolve(p,np.atleast_1d(t),m,np.atleast_1d(angle),ep,10550.,np.atleast_1d(az),shift,-1)
     clk,hz,cold,warm,lo,hi=margins(a,'A','weak')
     if report:
      return dict(ep=ep,m=m,shift=shift,t=t,rotation=angle,az=az,f0=a[0,1,0],f1=a[1,1,0],b0=a[0,0,0],b1=a[1,0,0],clk=clk[0],hz=hz[0],lo=lo[0],hi=hi[0])
     return np.maximum(clk,hz)
    res=differential_evolution(obj,[(408,415.5),(250,330),(139,151)],seed=345,vectorized=True,updating='deferred',polish=False,maxiter=45)
    q=obj(res.x,True)
    records.append(q)
    print(ep,m,shift,round(res.fun,4),np.round(res.x,4))
 save('optimized',records)
if __name__=='__main__':run()
