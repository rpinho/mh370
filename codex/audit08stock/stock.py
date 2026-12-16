from bench import *
from scipy.interpolate import PchipInterpolator
curves={}
for lvl in np.unique(table[:,0]):
 subset=table[table[:,0]==lvl]
 s=subset[np.argsort(subset[:,1])]
 x=s[:,1];freqs=1/s[:,4]
 curves[lvl]=(x,freqs,PchipInterpolator(x,freqs),PchipInterpolator(x,x/s[:,5]))
 assert np.allclose(curves[lvl][2](x),freqs)
def gridrates(fl,kt):
 rate=np.zeros((4,len(fl)));off=0.;count=0.
 for lvl,(x,y,pc,pd) in curves.items():
  w=np.interp(fl,list(curves),[float(q==lvl)for q in curves])
  if w.max()<=1.e-10:continue
  v=kt.clip(x[0],x[-1]);out=(kt>x[-1])|(kt<x[0])
  j=np.searchsorted(x,kt).clip(1,len(x)-1)
  linear=y[j-1]+(y[j]-y[j-1])*(kt-x[j-1])/(x[j]-x[j-1])
  rate+=w*np.array([pc(kt),linear,pd(kt),pc(v)])
  off+=w*out;count+=w
 assert np.max(abs(count-1))<1.e-8 and rate.min()>0
 return rate,off
def getpath(x,dt):
 gen=bridge if x['mode']=='bridge' else flight
 return gen(np.unique(np.r_[times(dt),link]),x['fl'],x['mach'],x['steer'],x['turn'],x['mode'])
def calc(x,dt):
 p=getpath(x,dt)
 cut=slice(indices(p,t.BTO_ARC_TIMES_SEC[0]),indices(p,anchor)+1)
 tt,ve,vn,vz,V,U,W,m,qs,T,h=[p[k][cut]for k in 'ts ve vn vz tas u v m qS T h'.split()]
 acc=np.gradient(np.array([ve,vn,vz]),tt,axis=1)
 acc[2]+=G0
 tan=np.sum(np.array([ve-U,vn-W,vz])*acc,axis=0)/V
 n2=np.sum(acc*acc,axis=0)-tan**2
 i=np.searchsorted(tt,link);b=DEFAULT_B777
 def polar(mass):
  cl=mass*np.sqrt(n2)/qs
  cd=b.cd0+b.k_induced*cl**2+b.cdw_coeff*np.maximum(m-b.mdd_ref+b.mdd_cl_slope*(cl-.45),0)**4
  thrust=qs*cd+mass*tan
  assert thrust.min()>0
  return thrust*b.sfc_ref_kg_ns*(1+b.sfc_mach_slope*(m-.84))*np.sqrt(T/b.t_ref_k)*b.age_factor
 def rev(r):return -cum(r[...,::-1],tt[::-1],initial=0.)[...,::-1]
 def need(trap):
  m0=b.zfw_kg+trap
  mass=m0+1.8*(tt[-1]-tt)
  for _ in range(14):
   new=m0+rev(polar(mass))
   if abs(mass-new).max()<1.e-7:return new-m0
   mass=new
  raise ArithmeticError
 nom=need(500);free=need(0)
 assert abs(nom[0]-x['req'])<(.25 if dt<2 else .02)
 stock=38000.+b.zfw_kg-1.9*(tt-tt[0])
 for _ in range(14):
  new=38000.+b.zfw_kg-cum(polar(stock),tt,initial=0.)
  if abs(new-stock).max()<1.e-7:break
  stock=new
 else:raise ArithmeticError
 mult=np.sqrt(T/np.maximum(216.65,288.15-.0065*h))
 rate,out=gridrates(h/30.48,V/K/mult)
 rate=rate*mult/3600
 q=rev(rate)
 for _ in range(14):
  d=qs/(G0*Z*np.exp(L*q))
  factor=(.034*d+.051*n2/G0**2/d+tan/G0)/(.034*d+.051/d)
  assert np.min(factor)>.1
  new=rev(rate*factor)
  if abs(new-q).max()<1e-10:break
  q=new
 else:raise ArithmeticError
 req=Z*np.expm1(L*new[:,i])
 f=flags(x)
 passed0=all(f[k]for k in ['time','later','call','early'])
 passed4=passed0 and all(abs(v)<=43 for k,v in x.items()if k.startswith('arc7_'))
 return dict(mode=x['mode'],id=int(x['id']),fl=x['fl'],mach=x['mach'],pre=int(passed0),final4=int(passed4),old=int(other(x)['all4']),oldpre=int(f['full']),stock28=newstock(stock[i]),wdiff=nom[0]-x['req'],off_min=rev(out)[i]/60,polar500=F-500-nom[i],polar=F-free[i],curve=F-req[0],linear=F-req[1],distance=F-req[2],clip=F-req[3])
def newstock(m):return m-DEFAULT_B777.zfw_kg
def run():
 out=[]
 for fam in ['fresh','bridge']:
  for x in load(fam):
   out.append(calc(x,2.))
  print(fam,len(out),flush=True)
 wr('stock',out)
if __name__=='__main__':run()
