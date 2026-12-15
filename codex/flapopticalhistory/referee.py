from analyze import *
import math
def ref(n,b,u):
 f=(raw/(n+'.ascii')).read_text().splitlines()
 assert f[0].strip()=='Dataset: '+u.split('/')[-1] and len(f)==50
 xs=[float(x) for x in f[1].split(',')[1:]]
 assert len(xs)==120 and max(abs(v-89-(i+.5)/24) for i,v in enumerate(xs))<.000051
 data=[];a=[];t=[];t2=[];areas=[];v=[]
 for i,line in enumerate(f[2:]):
  l,*q=line.split(',');yy=float(l.split('=')[1].split(']')[0])
  lat=-37-(i+.5)/24
  assert abs(yy-lat)<.000051 and len(q)==120
  data.append([int(x) for x in q])
  w=math.cos(math.radians(lat));ell=w/(1-.00669437999*math.sin(math.radians(lat))**2)**2
  for k in data[-1]:
   if k==-32767 or not ((50<=k<=30000) if b=='Kd_490' else (-30000<=k<=25000)):continue
   z=k*.0002 if b=='Kd_490' else k*.0001+2.5
   assert -.51<z<=6
   a.append(z*w);t.append(w);t2.append(ell);areas.append(z*ell);v.append(z)
 assert (decode(n,b,u)==np.array(data)).all()
 if not v:return np.nan,np.nan,0,np.nan
 return math.fsum(a)/math.fsum(t),math.fsum(areas)/math.fsum(t2),len(v),math.fsum(v)/len(v)
def test():
 a=np.array([-32767,-30001,-30000,-25000,0,49,50,25000,25001,30000,30001])
 assert np.allclose(convert(a,'Kd_490'),[np.nan]*6+[.01,5,5.0002,6,np.nan],equal_nan=True)
 assert np.allclose(convert(a,'adg_443'),[np.nan]*2+[-.5,0,2.5,2.5049,2.505,5]+[np.nan]*3,equal_nan=True)
 assert np.isnan(avg(np.full((48,120),np.nan)))
 assert abs(W.sum()-6371.0088**2*np.radians(5)*(np.sin(np.radians(39))-np.sin(np.radians(37))))<1e-8
 rng=np.random.default_rng(370196)
 weights=np.cos(np.radians(37+(np.arange(48)+.5)/24))
 assert (W[0]>W[-1]).all()
 err=[];delta=[];scr=[]
 for i in range(4096):
  mask=rng.random((48,120))<rng.uniform(.1,.95)
  v=np.broadcast_to(np.arange(48)[:,None],mask.shape).astype('f8');v[~mask]=np.nan
  exp=np.average(np.arange(48),weights=weights*mask.sum(1))
  err.append(abs(exp-avg(v)))
  assert avg(v)<np.nanmean(v)
  v=np.where(mask,12.34,np.nan);assert np.isclose(avg(v),12.34)
  k=rng.integers(0,2);v=np.where(mask,rng.normal(size=mask.shape),np.nan)
  scrambled=v.ravel()[rng.permutation(v.size)].reshape(v.shape)
  delta.append(avg(v+(-1)**k*.005)-avg(v)-(-1)**k*.005)
  scr.append(avg(scrambled)-np.nanmean(scrambled))
 print('4096 mask trials max gradient and injection errors, scrambled bias',max(err),max(np.abs(delta)),np.mean(scr))
 assert max(err)<1e-10 and max(np.abs(delta))<1e-12 and abs(np.mean(scr))<2e-5
 controls=[];fields={}
 for (n,b,u),q in zip(inventory(),csv.DictReader(open('composites.csv'))):
  v,e,j,p=ref(n,b,u)
  if not j:
   assert q['valid']=='0' and q['mean']=='nan'
  else:assert abs(v-float(q['mean']))<5.1e-11 and j==int(q['valid']) and abs(p-float(q['unweighted']))<5.1e-11
  fields[n]=convert(decode(n,b,u),b)
  controls.append(dict(product=n,ascii=v,ellipsoid=e,ellipsoid_minus_sphere=e-v,unweighted_minus_sphere=p-v))
 print('ASCII matched, valid_mask and mean, max absolute weight changes ellipsoid, none',len(controls),max(abs(x['ellipsoid_minus_sphere']) for x in controls),max(abs(x['unweighted_minus_sphere']) for x in controls))
 output('checked',controls)
 assert len(controls)==220
 current=list(csv.DictReader(open('composites.csv')))
 assert [v for v in current if v['year'] in ('2013','2014')]==list(csv.DictReader(open('prior.csv')))
 print('Exact legacy match 20/20')
if __name__=='__main__':test()
