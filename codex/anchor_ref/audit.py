"""Offline audit. Only CSV inputs, Python 3.10+, no upstream modules."""
from math import exp,log,sqrt,atan,tan
import csv,random
from concurrent.futures import ProcessPoolExecutor
def read(n):
 with open('inputs/'+n+'.csv') as fp:return list(csv.DictReader(fp))
lb=.45359237; K=1852/3600; R=287.05287; G=9.80665; Z=174369.; F=73908*lb
def solve(f,l=.1,r=2.):
 assert f(l)>0 and f(r)<0
 for _ in range(52):
  m=(l+r)/2
  if f(m)>0:l=m
  else:r=m
 return (l+r)/2
def advance(m,k,h,coef):
 a,b=coef
 if not b:return m*exp(-k*h*a)
 s=sqrt(a/b)
 return s*tan(atan(m/s)-sqrt(a*b)*k*h)
def controls():
 r=random.Random(483902)
 for coef in [(.039,0),(5100,3.5e-8)]:
  cases=[]
  for _ in range(4096):
   m=r.uniform(170000,240000);k=r.uniform(.5,1.5);h=r.uniform(.01,2.)
   # RK4, independent of analytic propagation
   a,b=coef
   def d(z):return -(a+b*z*z if b else a*z)*h*k/16
   n=m
   for j in range(16):
    x=d(n);y=d(n+x/2);z=d(n+y/2);w=d(n+z)
    n+=(x+2*y+2*z+w)/6
   hats=solve(lambda u:advance(m,u,h,coef)-n)
   assert abs(hats-k)<1e-9
   cases.append((hats,k))
  assert not any(abs(a-b)<1e-9 for (a,_),(_,b) in zip(cases,cases[1:]+cases[:1]))
def temp(fl):return 288.15-fl*30.48*.0065
def cubic(fl,v):
 data=sorted((float(r['kt']),1/float(r['hours'])) for r in read('range') if float(r['FL'])==fl)
 # Only the last two intervals are used, with continuation at the upper edge.
 h=[b[0]-a[0] for a,b in zip(data,data[1:])]
 u=[(b[1]-a[1])/t for a,b,t in zip(data,data[1:],h)]
 slopes=[0.]
 for i in range(1,len(h)):
  p=2*h[i]+h[i-1];q=2*h[i-1]+h[i]
  slopes.append((p+q)/(p/u[i-1]+q/u[i]))
 slopes.append(((2*h[-1]+h[-2])*u[-1]-h[-1]*u[-2])/(h[-1]+h[-2]))
 i=max(j for j,(x,y) in enumerate(data[:-1]) if x<=v)
 assert i>0
 t=(v-data[i][0])/h[i]
 return data[i][1]+h[i]*t*(slopes[i]+t*(3*u[i]-2*slopes[i]-slopes[i+1]+t*(slopes[i]+slopes[i+1]-2*u[i])))
def coeff(law,fl,v,w=1.):
 if law=='curve':return log((Z+F)/Z)*w*cubic(fl,v),0.
 scale,ratio,wave,slope=map(float,read('parameters')[0].values())
 t=temp(fl);M=v*K/sqrt(1.4*R*t)
 qs=101325*(t/288.15)**(G/(.0065*R))*.7*M*M*427.8/G
 c=scale*w*sqrt(t/220)*(1+slope*(M-.7))/(Z+F/2)
 return c*qs*(1+wave*max(M-.8,0)**2),c*ratio/qs
def audit(law):
 rows=read('radar')
 known={x['source']:float(x['scale']) for x in read('anchors') if x['method']==law}
 limits=[[float(x['root']) for x in read('roots') if x['law']==law and x['initial']=='fixed' and int(x['overhead'])==extra] for extra in (0,70,150)]
 assert all(len(y)==8 for y in limits)
 result=[]
 def add(label,k):
  result.append([law,label,'%.9f'%k,*[sum(k<=z for z in y) for y in limits]])
 def fit(mode='base',subset=None,frac=1.,start=43800.,duration=1.,dv=0.):
  parts=[]
  for j,r in enumerate(rows):
   if subset and j+1 not in subset:continue
   _,h,f,v,m,i,n=map(float,r.values())
   v+=dv
   if mode=='mach':v=m*sqrt(1.4*R*temp(f))/K
   co=coeff(law,f,v)
   if v>500:
    cap=coeff(law,f,500)
    if mode=='tangent':
     left=coeff(law,f,499.999)
     co=tuple(c+(v-500)*1000*(c-l) for c,l in zip(cap,left))
    else:co=tuple(c+frac*(z-c) for c,z in zip(cap,co))
   parts.append((Z+i*lb,Z+n*lb,h*duration,co))
  def residual(k):
   if subset:return sum(advance(i,k,h,c)-n for i,n,h,c in parts)
   m=Z+start
   for _,_,h,c in parts:m=advance(m,k,h,c)
   return m-Z-F
  return solve(residual)
 base=fit()
 assert abs(base-known['Boeing'])<1.e-6,(base,known)
 add('all',base)
 for frac in (0,.25,.5,.75,1.25):add('excess_'+str(frac),fit(frac=frac))
 for mode in ('tangent','mach'):add(mode,fit(mode))
 for label,seq in [('supported',[1,2,5]),('FL350',[1,2]),('FL300_supported',[5]),('unsupported',[3,4])]:add(label,fit(subset=seq))
 for shift in (-.5,.5):add('kt_'+str(shift),fit(dv=shift))
 for delta in (-50,50,96563*lb-43800,480600*lb-Z-43800):add('start_kg_%+.3f'%delta,fit(start=43800+delta))
 add('clock',fit(duration=(81*60+23)/(1.355*3600)))
 for sign in [-1,1]:
  add('joint_'+str(sign),fit(dv=-sign*.5,start=43800+50*sign,duration=1-sign*.007/1.355))
 x,y=read('acars')
 v=(float(x['mach'])+float(y['mach']))/2*sqrt(1.4*R*temp(350))/K
 w=sqrt((273.15+(float(x['SAT_C'])+float(y['SAT_C']))/2)/temp(350))
 c=coeff(law,350,v,w)
 m,n=(float(z['GWT_lb'])*lb for z in (x,y))
 def gross(a,b):return solve(lambda u:advance(a,u,1/12,c)-b)
 assert abs(gross(m,n)-known['gross'])<1e-6
 add('gross',gross(m,n))
 for amp in [5,10,50]:
  add('gross_min_'+str(amp)+'lb',gross(m-amp*lb,n+amp*lb))
 for amp in [0,50,100]:
  add('fuel_min_'+str(amp)+'kg',gross(Z+44500-amp,Z+43800+amp))
 # Fraction of the out-of-support flow excess required to pass each fixed root.
 for i,k in enumerate(limits[0]):
  f=0. if fit(frac=0.)<=k else solve(lambda u:fit(frac=u)-k,0.,2.)
  assert fit(frac=f)-k<1.e-10 and (f==0 or fit(frac=f-.00001)>k)
  result.append([law,'fraction_for_case_'+str(i),'%.9f'%f,'','',''])
 failures=[1,0] if law=='curve' else [0,0]
 assert [next(x[3] for x in result if x[1]==case) for case in ['supported','excess_0']]==failures
 assert all(0<float(x[2])<1 for x in result[-8:])
 # Minimum reduction in recorded gross fall by changing both endpoints equally.
 for i,k in enumerate(limits[0]):
  shift=solve(lambda b:gross(m-b*lb,n+b*lb)-k,0.,200.)
  assert abs(gross(m-shift*lb,n+shift*lb)-k)<1e-9
  result.append([law,'gross_lb_each_for_case_'+str(i),'%.9f'%shift,'','',''])
 return result
if __name__=='__main__':
 controls()
 with ProcessPoolExecutor(2) as p:
  with open('tests.csv','w') as fp:
   out=csv.writer(fp,lineterminator='\n')
   out.writerow(['method','case','value','pass0','pass70','pass150'])
   for table in p.map(audit,['curve','smooth']):out.writerows(table)
