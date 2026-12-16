from report import *
from b777_fuel import fuel_flow_kg_s as burn, isa_atmosphere
from scipy.integrate import quad,solve_ivp
lb=.45359237
F=73908*lb
Z=174369.
K=1852/3600
L=np.log1p(F/Z)
table=np.genfromtxt('range.csv',delimiter=',',skip_header=1)
assert table.shape==(22,6)
def level(fl,kt,mach,mode):
 temp=isa_atmosphere(fl*100)[1]
 if mode=='kt':mach=kt*K/(GAMMA_AIR*R_AIR*temp)**.5
 if mode=='both':temp=(kt*K/mach)**2/(GAMMA_AIR*R_AIR)
 return temp,mach,lambda mass:burn(mass,fl,mach,temp)['ff_kg_s']
def comparebench():
 out=[];legs=[]
 for mode in ['kt','mach','both']:
  for fl,kt,mach,mrc,h,nm in table:
   temp,m,ff=level(fl,kt,mach,mode)
   def duration(trap):
    return quad(lambda stock:1/ff(DEFAULT_B777.zfw_kg+stock),trap,F,epsabs=1.e-6)[0]/3600
   hours=duration(0)
   out.append(dict(mode=mode,fl=fl,kt=kt,m=m,T=temp,h=h,hours=hours,hours500=duration(500),ratio=hours/h,error_pct=(hours/h-1)*100))
  stock=43800
  for j,h,fl,kt,mach,l0,l1 in np.genfromtxt('radar.csv',delimiter=',',skip_header=1):
   temp,m,ff=level(fl,kt,mach,mode)
   def forward(dt):
    z=solve_ivp(lambda t,y:[-ff(DEFAULT_B777.zfw_kg+y[0])],(0,h*3600-dt),[stock],rtol=1e-11,atol=1.e-6)
    assert z.success
    return z.y[0,-1]
   predicted=forward(0)
   legs.append(dict(mode=mode,j=j,m=m,T=temp,initial=stock,stock=predicted,baseline=l1*lb,error=predicted-l1*lb,burn=stock-predicted,ref_burn=(l0-l1)*lb,at1825=forward(159) if j==5 else ''))
   stock=predicted
  print(mode,legs[-1])
  for f in [300,350,400]:
   print(f,np.round([x['error_pct']for x in out if x['mode']==mode and x['fl']==f],2))
 print(F, (75425-73908)*lb*159/(.092*3600))
 wr('performance',out);wr('segments',legs)
if __name__=='__main__':comparebench()
