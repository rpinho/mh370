import numpy as np,json
from model import evaluate,rms,cases
from scipy.optimize import least_squares
t=np.arange(62.)
fits=[]
for ref in [206.15,200.]:
 y=evaluate(t,(ref,0),[0])
 for case in cases:
  for degree in [0,1,2]:
   def objective(a):return evaluate(t,case,a*100)-y
   r=least_squares(objective,np.zeros(degree+1))
   assert r.success
   fits.append(dict(reference=ref,case=case,degree=degree,coefficients=(r.x*100).tolist(),error=rms(r.fun)))
with open('frozen.json','w') as f:json.dump(fits,f,indent=2)
