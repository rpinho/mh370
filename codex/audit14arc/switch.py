from reweight import *
from scipy.optimize import brentq
def changes(m,step,stock,kind,mask,label):
 sd=45 if m==3 else 10
 original=priors(step,stock,m)['hub']
 row=original.sum(1)
 def mass(setting):
  if kind=='height':mu=sgn(lat,curve(lat,setting))
  elif kind=='timing':mu=sgn(lat,curve(lat,20000,delta=setting))
  else:mu=setting
  prior=row[:,None]*offset(mu,sd)
  return norm(prior*(1-mask))
 low,high={'timing':(-43,43),'height':(0,40000),'nm':(-5,5)}[kind]
 gridtest=np.linspace(low,high,201)
 prev=peak(mass(low))
 data=[]
 for a,b in zip(gridtest,gridtest[1:]):
  key=peak(mass(b))
  if key!=prev:
   def f(t):
    z=mass(t)
    return z[prev]-z[key]
   point=brentq(f,a,b)
   q=mass(point)
   data.append(dict(m=m,step=step,stock=stock,mask=label,kind=kind,value=point,lat0=lat[prev[0]],off0=off[prev[1]],lat1=lat[key[0]],off1=off[key[1]],km=distance(key,prev),normalized_share=q[key],diff=f(point),larger=int((q>max(q[prev],q[key])+1e-9).sum())))
  prev=key
 return data
if __name__=='__main__':
 out=[]
 for step,stock in [(20,'hub'),(1.25,'hub'),(1.25,'boeing')]:
  for m in (1,2,3):
   for label,mask in [('source',p['pod_eff']),('native',native)]:
    for k in ['nm','height','timing']:
     z=changes(m,step,stock,k,mask,label);out.extend(z)
     if step==20 and label=='source':print(m,k,[(round(x['value'],3),round(x['km'],2))for x in z])
 wr('switches',out)
