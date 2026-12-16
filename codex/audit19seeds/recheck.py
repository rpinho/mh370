"""Independent offline scoring of derived MH370 drift kernels. No code imported from the studies."""
from catalogs import *
from collections import defaultdict
import numpy as np,json
from scipy.special import logsumexp,ndtr
from scipy.signal import lfilter
from functools import lru_cache
lat=-25.-.5*np.arange(31)
def metrics(ll):
 p=np.exp(ll-logsumexp(ll))
 assert np.all(np.isfinite(p)) and abs(p.sum()-1)<1.e-10
 lo,hi=np.interp([.05,.95],np.cumsum(p[::-1]),lat[::-1])
 return dict(mode_s=-lat[ll.argmax()],mean_s=-(lat@p),north90_s=-hi,south90_s=-lo,band=(logsumexp(ll[19:22])-logsumexp(ll[24:27]))/np.log(10),point=(ll[20]-.28*ll[24]-.72*ll[25])/np.log(10),mass35=p[19:22].sum(),mass375=p[24:27].sum())
def delayed(a):
 # Causal mixture of 7 exponential waiting times by recursive filtering.
 out=np.zeros_like(a)
 for r,beta in enumerate([45,45,60,120,110,120,50]):
  for x,w in zip(*np.polynomial.hermite.hermgauss(7)):
   q=np.exp(-5/(beta*np.exp(.6*np.sqrt(2)*x)))
   out[:,r]+=w/np.sqrt(np.pi)*lfilter([1-q],[1,-q],a[:,r],axis=-1)
 return out
def ll_wio(z,observations):
 total=z.sum(axis=(1,2))
 return sum(np.log(.92*z[:,r,d//5]/np.maximum(total,1e-12)+.08/1540+1e-12) for r,d,c in observations)
def wa(d,n,seed):
 y=[]
 rng=np.random.default_rng(seed)
 for a,b,cc in zip(d['n_wa_by_lat'],d['n_wio_by_lat'],d['wa_subregion_counts']):
  assert sum(cc)==a
  r=(cc@[.25,.8,2.5,.7])/a if a else 1.
  trials=rng.dirichlet(np.array([a,b,2000-a-b])+.5,1500)
  odds=trials[:,0]/np.maximum(trials[:,1],1.e-12)*rng.lognormal(np.log(r),.97,1500)
  y.append(logsumexp(-n*np.log1p(odds))-np.log(1500))
 return np.array(y)
def derived(f):
 with np.load(f) as data:v={k:a for k,a in data.items()}
 is_f=v['item_type']=='flaperon';w=float(v['windage_pct']);l=float(v['leeway_deg'])
 seed=(20261214+int(abs(l)*10) if is_f else 20261299)+int(w*100)
 z=delayed(v['wio_probs'])
 result={};wac={}
 for label,obs in groups().items():
  if '_' in label and label.startswith('registry10_'): continue
  observations=obs[:1] if is_f else obs[1:]
  if len(observations) not in wac:wac[len(observations)]=wa(v,len(observations),seed)
  result[label]=[ll_wio(z,observations),wac[len(observations)]]
 if is_f:
  for lag in [14,30]:
   m=v[f'sst_lag{lag}_mean'];s=np.hypot(1.5,v[f'sst_lag{lag}_sd'])
   result[lag]=np.log((ndtr((22.-m)/s)-ndtr((18.-m)/s))/4)
 return (w,l),result
def score_sweep():
 rows=[]
 for wind in ['ncep','metopa']:
  for stokes in ['0.012','0.0']:
   files=sorted(f for f in Path("runs").glob(f"{wind}_{stokes}_*.npz") if int(f.stem.split("_")[-1])<20150000)
   if len(files)!=29:continue
   flap=[derived(f) for f in files[:25]];panels=[derived(f) for f in files[25:]]
   assert all(k[0]>=.8 for k,_ in flap) and all(k[1]==0 for k,_ in panels)
   for label,lag in [(q,14) for q in ['original10','original7','omit_D10','matched7','registry10','confirmed3','photo10']]+([('original10',30)] if stokes=='0.012' else []):
    for (w,l),f in flap:
     for (wp,_),b in panels:
      obs=f[label][0]+b[label][0];a=f[label][1]+b[label][1];s=f[lag]
      for comp,ll in [('wio_only',obs),('wio_plus_wa',obs+a),('wio_plus_sst',obs+s),('full_joint',obs+a+s)]:
       rows.append(dict(wind=wind,stokes=stokes,catalog=label,lag=lag,flap=w,angle=l,panel=wp,component=comp,**metrics(ll)))
 if not rows:return
 write('grid.csv',rows)
 agg=defaultdict(list)
 for q in rows:agg[tuple(q[k] for k in ['wind','stokes','catalog','lag','component'])].append(q)
 summary=[]
 for (wind,s,label,lag,comp),sub in agg.items():
  assert len(sub)==100
  b=np.array([x['band'] for x in sub]);p=np.array([x['point'] for x in sub])
  summary.append(dict(wind=wind,stokes=s,catalog=label,lag=lag,component=comp,band_wins=sum(b>0),point_wins=sum(p>0),min_band=b.min(),median_band=np.median(b),max_band=b.max(),min_point=p.min(),median_point=np.median(p),max_point=p.max(),modes_in_A=sum(34.5<=q['mode_s']<=35.5 for q in sub),median_mass35=np.median([q['mass35'] for q in sub])))
 write('grid-summary.csv',summary)
