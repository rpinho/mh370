"""Weather substitution with commands frozen. Height changes only in satellite observation geometry."""
from sensitivity import *
class Field:
 def __init__(self,which):
  for name in ['air','uwnd','vwnd']:
   s=Path(which+'_'+name+'.txt').read_text()
   tm,lev,y,x=[np.fromstring(u,sep=',') for u in re.findall(r'\.(?:time|level|lat|lon)\[\d+\]\n([^\n]+)',s)]
   assert list(tm)==[1877466.,1877472.,1877478.] and np.all(np.diff(y)==-2.5) and np.all(np.diff(x)==2.5)
   z=np.full((len(tm),len(lev),len(y),len(x)),np.nan)
   for i,j,k,r in re.findall(r'^\[(\d+)\]\[(\d+)\]\[(\d+)\], (.+)$',s,re.M):
    z[int(i),int(j),int(k)]=np.fromstring(r,sep=',')
   assert np.isfinite(z).all()
   setattr(self,name,z[:,::-1,::-1,:].copy())
  self._t0=64800;self._dt=21600
  self._lat0=y[-1];self._lon0=x[0];self._dlat=self._dlon=2.5
  self.log_p=np.log(lev[::-1])
def run():
 setclock()
 out=[]
 for which in ['source','R1','R2']:
  path.atm=atm if which=='source' else Field(which)
  prefix.cache_clear()
  for q in read('boundary')+read('individual'):
   if not (q['passes']and(q['polar500']>=0 or q['limit']==30 or (q['limit']==58 and q['polar']>=0))):continue
   label=addcase(q['family'],q['hold'])
   args=(label,.96,'early',.5,q['fl'],q['mach'],q['steer'],900.,0.)
   p=route(*args)
   assert p['lat'].min()>=-40 and p['lat'].max()<=15 and p['lon'].min()>=85 and p['lon'].max()<=100
   a=p if which=='source' else adjust(p,which)
   err=timing(a,B)-t.BTO_ARC_OBS_US[1:6]
   at=timing(a,etime)-et
   f=fuel(p)
   out.append(dict(id=q['id'],limit=q['limit'],weather=which,rms26=rms(err),peak=max(abs(err)),peak7=max(abs(v) for v in terminal(a).values()),lat=a['lat'][indices(a,anchor)],lon=a['lon'][indices(a,anchor)],call=rms(freq(a,phone)-obs),later=rms((freq(a,t.BFO_CRUISE_TIMES_SEC)-t.BFO_CRUISE_OBS_HZ)[1:]),t2=at[2],**f))
  prefix.cache_clear()
 path.atm=atm
 for x in out:
  if x['limit']==60:print(x['id'],x['weather'],*[round(x[k],3) for k in ['rms26','peak','peak7','call','later','polar500','curve','lat']])
 wr('weather',out)
if __name__=='__main__':run()
