from route import *
from scipy.integrate import solve_ivp
import early as e
origins={'source':(6.50,96.50),'west':(6.50,96.35),'nw':(6.65,96.34),'prior':(6.5770,96.3423)}
def single(pt,course,fl=350,mach=.84):
 def vel(clock,x):
  u,v,T,_=atm.sample(start+clock,fl,*x)
  return t._ground_vel_from_steering('const_true_track',course,mach*math.sqrt(GAMMA_AIR*R_AIR*T),u,v,0.)[:2]
 def deriv(clock,x):
  a,b=vel(clock,x)
  return np.degrees([b/R,a/R/math.cos(math.radians(x[0]))])
 z=solve_ivp(deriv,(0,e.clock[-1]),pt,t_eval=e.clock,max_step=30,rtol=1e-11,atol=1e-11,method='DOP853')
 y,x=z.y
 bt=e.bto((x,y),fl*30.48)
 sanity=[t.predict_bto_us(start+tm,a,b,fl*100)for tm,a,b in zip(e.clock,y,x)]
 np.testing.assert_allclose(sanity,bt,atol=1.e-4,rtol=0.)
 bf=np.array([t.predict_bfo_hz(start+tm,a,b,fl*100,*vel(tm,(a,b)))for tm,a,b in zip(e.clock,y,x)])
 out=bt-e.obs
 pick=np.array([0,2,3,4,5,7]);u=out[pick];w=e.width[pick]
 lo=max(-u-w);hi=min(-u+w)
 tmin=np.max(abs(u[:,None]-u)/(w[:,None]+w))
 return dict(course=course,fl=fl,mach=mach,lower=lo,upper=hi,gap=lo-hi,scale_min=tmin,peak=max(abs(u)/w),ordinary=max(abs(u[1:])),**{f't{i}':s for i,s in enumerate(out)},**{f'f{i}':s for i,s in enumerate(bf-e.col('freq_Hz'))})
if __name__=='__main__':
 block=[]
 for label,pt in origins.items():
  for c in range(280,331):block.append(dict(origin=label,**single(pt,c)))
 wr('origins',block)
 for tag in origins:
  rows=[q for q in block if q['origin']==tag]
  q=rows[20];print(tag,'300',np.round([q['t0'],q['t2'],q['t5'],q['t7'],q['gap'],q['scale_min']],3))
  print('possible', [r['course']for r in rows if r['gap']<=0], 'no bias',[r['course']for r in rows if r['peak']<=1])
