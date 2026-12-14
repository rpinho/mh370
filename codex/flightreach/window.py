import os,sys,csv
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from scipy.interpolate import CubicSpline
from scipy.integrate import cumulative_trapezoid as accu
root=Path(os.environ['MH_ROOT'])
sys.path.insert(0,str(root/'fuelanchor'))
import calibrate as z
from calibrate import a,f,e,s,c
from runpf import w
def controls():
 g=np.random.default_rng(390)
 flow=g.uniform(1,2,4096)
 k=g.uniform(.91,.98,len(flow)); t=g.uniform(19000,22000,len(flow))
 kg=k*flow*t
 lo,hi=kg/(flow*(t+30)),kg/(flow*(t-30))
 assert np.all((lo<k)&(hi>k))
 ks=np.roll(k,1)
 shuffled=((lo<ks)&(hi>ks)).sum()
 assert shuffled<250 and np.all(k+.01>hi) and np.all(k-.01<lo)
 print('4096 injected, shuffled hits',shuffled,'shifted hits 0')
def validate(path,law,k,stock):
 t,h,p,T,V,tan,n2,qS=path
 if law=='curve':
  v=V/f.K*np.sqrt(216.65/T)
  r=sum(weight*c.predict(v,f.table[f.table[:,0]==lvl],'curve')for lvl,weight in [(350,.4),(400,.6)])*np.sqrt(T/216.65)
 m=f.Z+stock*(t[-1]-t)/(t[-1]-t[0])
 for i in range(14):
  if law=='curve':
   d=qS/(f.G*m)
   rate=m*f.L*r*(.034*d+.051*n2/d+tan)/(.034*d+.051/d)
  else:rate=s.burn(a,T,V,qS,m,tan,n2)
  new=f.Z+stock-accu(rate*k/3600,t,initial=0.)
  if abs(new-m).max()<1e-7:break
  m=new
 assert i<13
 return new[-1]-f.Z
controls()
refs={(r['case'],int(r['turn']),r['law'],r['initial'],int(r['overhead'])):r for r in e.read(root/'fuelanchor/roots.csv')}
models={n:z.early(n)for n in ('curve','smooth')}
records=[];errors=[];penalties=[]
for r in e.read(root/'pressureheight/results.csv'):
 if not (r['mode']=='ray' and r['lat']=='-37.75' and r['n']=='960'):continue
 for sm in (0,1):
  path,_=z.model(r,sm,2);case=r['w']+'_'+r['kind']
  assert path[0][-1]==w.t1 and w.t1==f.end+120
  cases={}; budgets={}
  for lead in [60,90,120,150,180,220]:
   sel=path[0]<=w.t1-lead
   p=tuple(x[sel] for x in path)
   assert p[0][-1]==w.t1-lead
   for name,(sc,fw) in models.items():
    def need(k):return f.F-c.margin(p,'curve',k) if name=='curve' else s.trajectory(a,p,factor=k)
    K=np.linspace(.91,.99,5)
    N=CubicSpline(K,[need(v)for v in K])
    budgets[name,lead]=f.F-N(sc['Boeing'])
    for start in ('linked','fixed'):
     for extra in [0,70,150]:
      key=(case,sm,name,start,extra)
      baseline=sc['Boeing']
      def have(k):return (fw(k) if start=='linked' else f.F)-extra
      val=brentq(lambda v:have(v)-N(v),K[0],K[-1])
      errors.append(abs(validate(p,name,val,have(val))))
      if lead==120:assert abs(val-float(refs[key]['root']))<1e-7
      cases.setdefault(key,{})[lead]=val
  for left,right in [(90,150),(60,180)]:
   spans=[(budgets[n,left],budgets[n,right])for n in models]
   both=(max(0,*[x for x,y in spans]),min(150,*[y for x,y in spans]))
   penalties.append(dict(case=case,turn=sm,late=left,early=right,cubic_low=spans[0][0],cubic_high=spans[0][1],smooth_low=spans[1][0],smooth_high=spans[1][1],intersection_kg=max(0,both[1]-both[0])))
  for key,vals in cases.items():
   label,turn,method,stock,g=key
   coeff=models[method][0]['Boeing']
   assert np.min(np.diff(list(vals.values())))>0
   records.append(dict(case=label,turn=turn,law=method,stock=stock,penalty=g,**{'lead'+str(k):v for k,v in vals.items()},scale=coeff,primary=int(vals[90]<=coeff<=vals[150]),wide=int(vals[60]<=coeff<=vals[180]),width=vals[150]-vals[90]))
  print(case,sm,'max forward endpoint kg error',max(errors))
assert len(records)==96 and len(errors)==576 and max(errors)<.01
e.write('windows',records)
e.write('penalties',penalties)
for method in models:
 for stock in ['linked','fixed']:
  for g in [0,70,150]:
   rr=[r for r in records if (r['law'],r['stock'],r['penalty'])==(method,stock,g)]
   stat=lambda k:np.array([v[k]for v in rr])
   print(method,stock,g,stat('primary').sum(),stat('wide').sum(),stat('width').min(),stat('width').max(),stat('lead90').max(),stat('lead150').min())

assert all(r['intersection_kg']==0 for r in penalties if r['late']==90)
assert all(r['primary']==int(r['penalty'] in ([0,70]if r['law']=='curve' else [150]) and r['case'].startswith('R1'))for r in records)
for delay in [0,60,300,900]:
 first=120+delay
 print('first engine lead sec',first,'FL380 interval after first engine sec',delay,'seconds before sixth arc',max(0,first-(19*60+29.416-11*60)))
 assert (first>120)==(delay>0 and 380>290)
for late in (60,90):
 valid=[r for r in penalties if r['late']==late and r['intersection_kg']>0]
 assert len(valid)==(4 if late==60 else 0)
 if valid:
  lower=max(max(r['cubic_low'],r['smooth_low'])for r in valid)
  upper=min(min(r['cubic_high'],r['smooth_high'])for r in valid)
  print('shared R1 range',lower,upper)
  assert lower<=100<=upper
print('all checks passed')
