import sys,os
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
base=Path(os.environ['MH_ROOT']).resolve()
os.environ["MH_ROOT"]=str(base)
sys.path.insert(0,str(base/'pressurefuel'))
from runpf import A,f,s,e,w,model,C
models=['linear','curve','distance']
def controls():
 rng=np.random.default_rng(243);n=4096
 knots=np.sort(rng.uniform(.1,3.,size=(n,5)),1)
 x=np.arange(5.);p=PchipInterpolator(x,knots,axis=1)
 assert np.max(abs(p(x)-knots))<1e-12 and np.min(np.max(abs(p(x)-np.roll(knots,20,axis=0)),axis=1))>1e-9
 assert np.min(np.diff(p(np.linspace(0,4,151)),axis=1))>=0
 print('4096 injected curves, scrambled rejects, shape checks')
def predict(x,tbl,how):
 t=tbl[np.argsort(tbl[:,1])];v=t[:,1]
 assert np.min(x)>=min(v) and np.max(x)<=max(v)
 r=v/t[:,5] if how=='distance' else 1/t[:,4]
 if how=='linear':return np.interp(x,v,r)
 return PchipInterpolator(v,r)(x)
def omit():
 out=[]
 for lvl in [350,400]:
  rows=np.where(f.table[:,0]==lvl)[0]
  for i in rows:
   _,v,_,_,h,_=f.table[i]
   data=f.table[rows[rows!=i]]
   if v<min(data[:,1]) or v>max(data[:,1]):continue
   rates={k:predict(v,data,k) for k in models}
   rates['smooth']=1/s.endurance(s.fit(np.delete(f.table,i,axis=0)),lvl,v)[0]
   out.append(dict(fl=lvl,kt=v,**{k:float(100*(h*z-1))for k,z in rates.items()}))
 assert len(out)==5
 e.write('holdouts',out)
 for k in models+['smooth']:
  err=np.array([r[k] for r in out])
  print(k,err,abs(err).mean(),abs(err).max())
def margin(path,how,factor):
 t,h,p,T,V,tan,n2,qS=path
 assert np.max(abs(A.height(p)/30.48-380))<1e-5
 mult=np.sqrt(T/216.65)
 v=V/f.K/mult
 rate=sum(z*predict(v,f.table[f.table[:,0]==lvl],how)for lvl,z in [(350,.4),(400,.6)])
 q=t*0
 for i in range(12):
  d=qS/(f.G*f.Z*np.exp(f.L*q))
  a=(.034*d+.051*n2/d+tan)/(.034*d+.051/d)
  integrand=a*factor*rate*mult/3600
  step=(integrand[1:]+integrand[:-1])*.5*np.diff(t)
  new=np.r_[np.cumsum(step[::-1])[::-1],0.]
  if abs(q-new).max()<1e-11:return f.F-f.Z*np.expm1(f.L*new[0])
  q=new
 raise ArithmeticError
if __name__=='__main__':
 controls();omit();out=[]
 rows=[r for r in e.read(base/'pressureheight/results.csv') if r['mode']=='ray' and r['lat']=='-37.75' and r['n']=='960']
 refs={(r['case'],int(r['turn'])):r for r in e.read(base/'pressurefuel/cost.csv')if r['step']=='2' and r['before']=='120'}
 for r in rows:
  for sm in range(2):
   m,_=model(r,sm,2)
   p=tuple(z[m[0]<=f.end] for z in m)
   case=r['w']+'_'+r['kind'];ref=refs[case,sm]
   for k,add in [(1.,''),(.97,'97'),(.94,'94')]:
    margins={name:margin(p,name,k)for name in models}
    assert abs(margins['linear']-float(ref['local'+add]))<.05
    out.append(dict(case=case,turn=sm,factor=k,**margins,smooth=float(ref['smooth'+add])))
 e.write('stress',out)
 for name in models+['smooth']:
  x=np.array([r[name]for r in out]).reshape(8,3)
  print(name,x.min(0),x.max(0))
