from run import *
print('post hoc finer B positive counterexamples')
for key,tau in [('B',1253)]:
 v0=173.5*3600/tau;dist=173.5+(1281-tau)*516/3600
 for beta in np.arange(290.5,290.9,.02):
  x,y,b=g.fwd(*civil,beta,dist*1852);az=(b+180)%360
  shift=g.inv(x,y,*proxy)[2]/1852
  if shift>5:continue
  r=rows[1]
  for dv in [40,45,50,55]:
   z=solve((x,y),az,v0,float(r['vin']),dv,12276.1836044,12276.1836044)
   if z and z['ratio']<2 and z['rate']<=1.5:
    print(round(beta,2),dv,round(shift,4),{k:round(float(v),5) for k,v in z.items()})
    break
