from envelope import *
def trial(d,arrival,position,j,speed,tick=10):
 dr=upper(d,position,arrival,times[j],tick,mach0=speed)
 return early.obs[j]-boundary(position,dr+1,j)[0]
def backward(d,arrival,p,course,speed):
 # A single, constant ground track through a time-varying wind field. Does not impose entering track or the 18:22 fix.
 def f(t,y):
  x=np.clip(1+(t-arrival)/180,0.,1.)
  w=x*x*(3-2*x)
  m=speed+(d['cruise_mach']-speed)*w
  fl=350+(d['cruise_fl']-350)*w
  up=6*x*(1-x)/180*(d['cruise_fl']-350)*30.48
  u,v,T,_=atm.sample(t,fl,*y)
  tr=math.radians(course)
  h=math.sin(tr);k=math.cos(tr)
  gs=h*u+k*v+math.sqrt(GAMMA_AIR*R_AIR*T*m*m-up*up-(u*k-v*h)**2)
  return np.degrees([k,h/math.cos(math.radians(y[0]))])*gs/R
 z=solve_ivp(f,(arrival,times[5]),p,t_eval=times[[7,5]],method='DOP853',rtol=1.e-10,atol=1.e-10,max_step=30)
 assert z.success
 return z.y[:,::-1].T
if __name__=='__main__':
 a=[];s=[]
 for k,d in tracks.items():
  shift=float(controls[0]['entry_delay']) if k==tag else 0.
  arrival,p=prehold(d,shift)
  for j in (5,7):
   for speed in (.84,.86,.87,.88,.89,.90):
    val=trial(d,arrival,p,j,speed)
    a.append(dict(branch=k,utc=measure[j]['clock'],speed=speed,minimum_error_us=val))
    if k==tag:print(j,speed,round(val,3))
  if k!=tag:continue
  for speed in (.84,.86,.87,.88,.89,.90):
   def objective(track):
    x=backward(d,arrival,p,track,speed)
    return max(abs(predict_bto_us(times[j],*y,35000.)-early.obs[j]) for j,y in zip((5,7),x))
   opt=minimize_scalar(objective,bounds=(220,320),method='bounded')
   q=backward(d,arrival,p,opt.x,speed)
   points=[(g.inv(*starts['published'][::-1],*point[::-1])[2]/early.clock[j]/early.k)for j,point in zip([5,7],q)]
   print('example',speed,round(opt.x,3),round(opt.fun,3),np.round(points,2))
   s.append(dict(speed=speed,track=opt.x,peak_error=opt.fun,first_inbound_minimum_kt=points[0],second_inbound_minimum_kt=points[1]))
 save('limits',a);save('straight_examples',s)
