from holds import *
from b777_fuel import isa_atmosphere,fl_to_hpa,fuel_flow_kg_s,GAMMA_AIR,G0
from scipy.integrate import quad
from math import sqrt,atan
p=DEFAULT_B777
start=tr.BTO_ARC_TIMES_SEC[0]
last=tr.BTO_ARC_TIMES_SEC[-1]
def temp(lo,hi):
 a,b=sorted(np.log([fl_to_hpa(lo),fl_to_hpa(hi)]))
 assert atm.log_p[0]<=a<=b<=atm.log_p[-1]
 vals=[]
 for v in [a,b,*[j for j in atm.log_p if a<j<b]]:
  i=np.searchsorted(atm.log_p,v)-1
  z=(v-atm.log_p[i])/(atm.log_p[i+1]-atm.log_p[i])
  vals.append(atm.air[:,i]*(1-z)+atm.air[:,i+1]*z)
 return np.min(vals)-.001
def coeff(lo,hi,minmach):
 Q=.5*GAMMA_AIR*isa_atmosphere(hi*100)[0]*p.wing_area_m2*minmach**2
 # Q above drag minimizer for every relevant mass
 assert Q>(p.zfw_kg+38500+352)*G0*sqrt(p.k_induced/p.cd0)
 rate=p.sfc_ref_kg_ns*(1+p.sfc_mach_slope*(minmach-.84))*sqrt(temp(lo,hi)/p.t_ref_k)*p.age_factor
 return np.array([p.cd0*Q,p.k_induced*G0**2/Q])*rate
def duration(total,trap,c,offset=100.):
 m0=p.zfw_kg+trap-offset;m1=p.zfw_kg+total-offset
 a,b=c
 integral=(atan(m1*sqrt(b/a))-atan(m0*sqrt(b/a)))/sqrt(a*b)
 assert abs(integral-quad(lambda m:1/(a+b*m*m),m0,m1)[0])<1e-8
 return integral
def stress(lo,hi,m0,m1,c):
 from fork_a_kinematics import fuel_flow_with_bank
 rng=np.random.default_rng(370)
 ratios=[]
 for _ in range(4096):
  fl=rng.uniform(lo,hi);m=rng.uniform(m0,m1);mass=rng.uniform(174300,213252)
  _,_,T,_=atm.sample(rng.uniform(start,last),fl,rng.uniform(-50,15),rng.uniform(70,125))
  actual=fuel_flow_with_bank(mass,fl,m,T,rng.uniform(0,25))['ff_kg_s']
  ratios.append(actual/(c[0]+c[1]*mass**2))
 assert min(ratios)>1.
 return min(ratios)
def main():
 maxpre=fuel_flow_kg_s(p.zfw_kg+38500+352,350,.84,atm.air.max()+.01)['ff_kg_s']*(start-tr.RADAR_T_SEC)
 print('pre maximum kg',maxpre,'temperature',atm.air.max())
 assert maxpre<452
 pre=coeff(350,350,.84)
 out=[]
 for name,lo,hi,mlo,mhi in [('refine',320,338,.805,.835),('initial',310,350,.790,.845)]:
  c=coeff(lo,hi,mlo)
  # Check both endpoints in mass squared for pre-phase dominance.
  test=[(pre-c)@[1.,u*u]for u in [174300,213252]]
  print(name,'T floor',temp(lo,hi),'pre minus bound',test,'test',stress(lo,hi,mlo,mhi,c))
  assert min(test)>=0
  for stock in stocks:
   total,trap=stocks[stock]
   t=duration(total,trap,c)
   minimum=c@[1.,(p.zfw_kg+trap-100)**2]
   # After exhaustion the clamped mass is at least Z+trap, so this rate remains conservative.
   deficit=minimum*max(0,last-start-t)
   q=dict(domain=name,stock=stock,total=total,trap=trap,T_floor=temp(lo,hi),max_pre_kg=maxpre,A=c[0],B=c[1],minimum_kg_s=minimum,max_s=t,at_least_early_s=anchor-start-t,min_deficit=deficit)
   out.append(q)
   print(stock,*np.round([total,t/60,(anchor-start-t)/60,deficit],2))
 wr('bounds',out)
if __name__=='__main__':main()
