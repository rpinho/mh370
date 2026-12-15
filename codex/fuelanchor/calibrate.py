import os,sys
from pathlib import Path
from scipy.optimize import brentq
from scipy.interpolate import PchipInterpolator
from contextlib import chdir
import numpy as np
root=Path(os.environ['MH_ROOT']).resolve()
sys.path.insert(0,str(root/'flowcurve'))
import compare as c
from compare import s,f,e,model
a=s.fit(f.table)
def controls():
 rng=np.random.default_rng(634)
 u=rng.uniform(.7,1.3,4096);d=rng.uniform(.03,.08,len(u));p=rng.uniform(.1,.2,len(u))
 m=np.exp(-u*d);n=np.exp(u*p)
 est=np.log(n/m)/(p+d)
 assert abs(est-u).max()<1e-12 and (abs(est-rng.permutation(u))<1.e-10).sum()<8
 for i in range(4096):
  v=brentq(lambda x:n[i]/m[i]*np.exp(-x*d[i])-np.exp(x*p[i]),.01,2.)
  assert abs(v-u[i])<1.e-9
 print('4096 known calibration roots checked')
def rate(fl,v):
 table=f.table[f.table[:,0]==fl];j=table[:,1].argsort();t=table[j];return PchipInterpolator(t[:,1],1/t[:,4])(v)*f.L
def early(method):
 with chdir(root/'fuelrange'):
  r=np.genfromtxt('radar.csv',delimiter=',',skip_header=1);x,y=e.read('acars.csv')
 T=273.15+(float(x['SAT_C'])+float(y['SAT_C']))/2
 ma=(float(x['mach'])+float(y['mach']))/2
 speed=ma*np.sqrt(1.4*f.R*f.standard(350*30.48))/f.K
 start,stop=[float(z['GWT_lb'])*f.lb for z in (x,y)]
 fuel=float(x['fuel_kg'])-float(y['fuel_kg'])
 def loss(m,fl,kt,h,temp=None):
  t,v,q=s.reference(fl,kt)
  w=1. if temp is None else np.sqrt(temp/t)
  if method=='curve':return m*rate(fl,kt)*h*w
  return s.burn(a,t*w*w,v*w,q,m)*h
 kg=loss((start+stop)/2,350,speed,1/12,T)
 mult=dict(gross=(start-stop)/kg,fuel=fuel/kg)
 for i,dt,level,v,_,first,last in r:
  mult['leg'+str(int(i))]=(first-last)*f.lb/loss(f.Z+(first+last)*f.lb/2,level,v,dt)
 if method=='curve':
  coeff=sum(rate(fl,v)*dt for _,dt,fl,v,*_ in r)
  def forward(k):return (f.Z+43800)*np.exp(-coeff*k)-f.Z
 else:
  def forward(k):
   m=f.Z+43800
   for _,dt,fl,v,*_ in r:
    state=s.reference(fl,v)
    for j in range(32):
     h=k*dt/32
     m-=h*s.burn(a,*state,m-h*s.burn(a,*state,m)/2)
   return m-f.Z
 mult['Boeing']=brentq(lambda x:forward(x)-f.F,.5,1.5)
 return mult,forward
def run():
 controls();out=[];factors=[]
 refs={(r['case'],int(r['turn'])):r for r in e.read(root/'flowcurve/stress.csv') if r['factor']=='1'}
 data={name:early(name) for name in ['curve','smooth']}
 for name,(mm,fw) in data.items():
  for k,v in mm.items():factors.append(dict(method=name,source=k,scale=v,first_kg=fw(v)))
  print(name,mm,fw(1.),flush=True)
 e.write('anchors',factors)
 for r in e.read(root/'pressureheight/results.csv'):
  if not (r['mode']=='ray' and r['lat']=='-37.75' and r['n']=='960'):continue
  for sm in [0,1]:
   raw,_=model(r,sm,2);p=tuple(q[raw[0]<=f.end] for q in raw);case=r['w']+'_'+r['kind']
   for name,(mm,fw) in data.items():
    def need(k):return f.F-c.margin(p,name,k) if name=='curve' else s.trajectory(a,p,factor=k)
    assert abs(f.F-need(1)-float(refs[case,sm][name]))<.1
    for g in ['fixed','linked']:
     def gap(k):return (f.F if g=='fixed'else fw(k))-need(k)
     for extra in [0,70,150]:
      v=brentq(lambda k:gap(k)-extra,.8,1.1,xtol=1e-9)
      assert abs(gap(v)-extra)<.001
      out.append(dict(case=case,turn=sm,law=name,initial=g,overhead=extra,root=v,gross=gap(mm['gross'])-extra,fuel=gap(mm['fuel'])-extra,boeing=gap(mm['Boeing'])-extra))
   print(case,sm,len(out),flush=True)
 e.write('roots',out)
if __name__=='__main__':run()
