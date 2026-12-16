"""Height-only range check, fixed horizontal paths and fixed flight pressure. No refit."""
from cross import *
import re
from scipy.interpolate import RegularGridInterpolator
@lru_cache(None)
def grid(which):
 s=Path(which+'_hgt.txt').read_text()
 tm,lev,y,x=[np.fromstring(u,sep=',') for u in re.findall(r'\.(?:time|level|lat|lon)\[\d+\]\n([^\n]+)',s)]
 assert list(tm)==[1877466.,1877472.,1877478.]
 z=np.full((len(tm),len(lev),len(y),len(x)),np.nan)
 for i,j,k,r in re.findall(r'^\[(\d+)\]\[(\d+)\]\[(\d+)\], (.+)$',s,re.M):
  z[int(i),int(j),int(k)]=np.fromstring(r,sep=',')
 assert np.isfinite(z).all()
 return RegularGridInterpolator(((tm-tm[1])*3600.+86400.,np.log(lev),y,x),z)
def adjust(p,which):
 z=grid(which)(np.column_stack([p['ts'],np.log(pres(p['h'])/100.),p['lat'],p['lon']]))
 return p|{'h':6356766*z/(6356766-z)}
def checks():
 setclock()
 out=[];shifts=[]
 for q in read('boundary'):
  if not(q['passes']and(q['polar500']>=0 or q['limit']==30)):continue
  label=addcase(q['family'],q['hold'])
  p=route(label,.96,'early',.5,q['fl'],q['mach'],q['steer'],900.,0.)
  for which in ['native','R1','R2']:
   a=p if which=='native' else adjust(p,which)
   err=timing(a,B)-t.BTO_ARC_OBS_US[1:6]
   at=timing(a,etime)-et
   out.append(dict(id=q['id'],limit=q['limit'],height=which,rms26=rms(err),peak=max(abs(err)),peak7=max(abs(v)for v in terminal(a).values()),h1_at_link=a['h'][indices(a,link)],h2=a['h'][indices(a,B[0])],h6=a['h'][indices(a,B[-1])],**{'arc'+str(i+2):v for i,v in enumerate(err)},**{'t'+str(i):v for i,v in enumerate(at)}))
  for scale in (.97,.99,1.,1.01):
   for sec in [-60,0,60]:
    info=fuel(p,anchor+sec,scale)
    shifts.append(dict(id=q['id'],limit=q['limit'],scale=scale,cutoff_shift=sec,**info))
  prefix.cache_clear()
 wr('height',out);wr('stress',shifts)
 for x in out:
  if x['limit']==60:print(x['id'],x['height'],*[round(x[k],2)for k in ['rms26','peak','peak7','t0','t2']])
if __name__=='__main__':checks()
