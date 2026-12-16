from overpass import *
from scipy.optimize import least_squares
out=[]
for tag,d in tracks.items():
 if not tag.startswith('image'):continue
 for dur in (0,180):
  def residual(x):
   q=dict(d,offset=x[0],straight_leg_min=d['straight_leg_min']+x[1]/60)
   p,_=model(q,dur,limit=20)
   return (p[:2]-target)*[111195,110700]
  def deriv(x):
   return np.array([(residual(x+h)-residual(x-h))/.02 for h in [.01*np.array([1,0]),.01*np.array([0,1])]]).T
  r=least_squares(residual,[0.,0.],jac=deriv,bounds=(-15,15),ftol=1e-7,xtol=1e-7,max_nfev=30)
  p,_=model(dict(d,offset=r.x[0],straight_leg_min=d['straight_leg_min']+r.x[1]/60),dur)
  out.append([tag,dur,*r.x,miss(p)])
  print(tag,dur,r.x,miss(p),flush=True)
with open('repair.csv','w') as f:
 w=csv.writer(f);w.writerow('tag duration entry_delay_s additional_leg_s miss_m'.split());w.writerows(out)
