from pathlib import Path
import obspy as ob,numpy as np,sys,json,csv,hashlib
import src.synthetic as syn
from src.config import *
from src.detector_c import *
from src.preprocess import *
G=build_7th_arc_grid()
TT=compute_tphase_travel_times(*G[:2],STATIONS[:4])
saved=json.load(open('saved.json'))['primary_4sta_results']['c']
limit=saved['frozen_thresh_p1e3']
def wr(fn,items):
 with open(fn+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(items[0]));w.writeheader();w.writerows(items)
def features(d,quick=True):
 E=[];S=[]
 for station in STATIONS[:4]:
  row=d[station.code];v=row['vel'];fs=row['fs']
  if not quick:
   q=extract_station_features(v,fs);E.append(q['env_t_z']);S.append(q['spec_ratio_z']);continue
  x=detrend_taper(v)
  def loge(a,b,s):return np.log10(np.maximum(compute_envelope_2hz(bandpass_sos(x,fs,a,b),fs,s),1e-20))
  E.append(robust_zscore(loge(1.,10. if fs>=30 else 8.5,6)).astype('f'))
  S.append(np.clip(robust_zscore(loge(3.,min(8.,.425*fs),8)-loge(.5,1.5,8)),-2.,4.).astype('f'))
 return np.stack(E),np.stack(S)
def score(es,t,g=G,tt=TT):
 assert t[0]+tt[0].min()>20 and t[-1]+tt[0].max()+80<es[0].shape[1]/2
 return score_detector_c(*es,np.ones(4,bool),*tt,t,*g)
def result(z):
 return dict(score=z['max_score'],lat=z['best_lat'],lon=z['best_lon'],t=z['best_t0'],hits=z['n_contributing'],passed=int(z['max_score']>=limit))
def raw(tr,start,n,scale):
 fs=tr.stats.sampling_rate;i=round((start-tr.stats.starttime)*fs);j=i+round(n*fs)
 if i<0 or j>tr.stats.npts:return None
 return dict(vel=(tr.data[i:j].astype(float)/scale).astype('f'),valid=True,missing_frac=0.,fs=fs)
def target():
 d={};files={}
 for s in STATIONS[:4]:
  tr=ob.read('records/'+s.code+'.mseed')
  assert len(tr)==1 and tr[0].id==s.code+'.'+s.loc+'.BHZ' and tr[0].stats.sampling_rate==s.fs
  d[s.code]=raw(tr[0],ob.UTCDateTime('2014-03-08'),5400,s.scale)
 E=features(d)
 for x,y in zip(E,features(d,False)):assert np.allclose(x,y,rtol=1e-5,atol=1e-6)
 tab=[]
 for label,a,b in [('available',0,2100),('core',1140,1500)]:
  tab.append(dict(scan=label,**result(score(E,np.arange(a,b+1.,2)))))
 lon,lat=np.loadtxt('reference.csv',delimiter=',').T
 lats=np.arange(-40.,-24.99,.5);g=(lats,np.interp(lats,lat,lon),np.zeros(len(lats)))
 tab.append(dict(scan='reference_core',**result(score(E,np.arange(1140.,1501,2),g,compute_tphase_travel_times(*g[:2],STATIONS[:4])))))
 print(tab,flush=True);wr('target',tab)
def read_day(root,date,inputs):
 import dataclasses
 traces=[];new=[]
 for s in STATIONS[:4]:
  p=root/'raw'/s.code;f=p/(date+'.mseed');tr=ob.read(f);inv=ob.read_inventory(p/'resp.xml')
  tr.merge(method=0)
  if len(tr)!=1:raise ValueError(f)
  tr=tr[0];scale=inv.get_response(tr.id,tr.stats.starttime).instrument_sensitivity.value
  traces.append(tr);new.append(dataclasses.replace(s,loc=tr.stats.location,fs=tr.stats.sampling_rate,scale=scale))
  inputs.append(dict(date=date,id=tr.id,rate=tr.stats.sampling_rate,scale=scale,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
 syn.STATIONS=new
 return traces
def analyse(root):
 rng=np.random.default_rng(37016);results=[];quiet=[];inputs=[]
 for day in range(1,16):
  date=f'2014-03-{day:02d}'
  if date in CONTROL_DATES or date==TARGET_DATE:continue
  if any((root/"raw"/s.code/(date+".mseed")).stat().st_size==0 for s in STATIONS[:4]):continue
  tracks=read_day(root,date,inputs)
  for hr in range(0,24,3):
   start=ob.UTCDateTime(date)+hr*3600+60
   d={s.code:raw(tr,start,8400,s.scale)for s,tr in zip(syn.STATIONS,tracks)}
   if any(r is None or np.ma.is_masked(r['vel']) for r in d.values()):continue
   t=np.arange(0.,5401.,2)
   base=features(d)
   if not quiet:
    for x,y in zip(base,features(d,False)):assert np.allclose(x,y,rtol=1e-5,atol=1e-6)
   quiet.append(dict(day=day,hour=hr,**result(score(base,t))))
   i=rng.integers(len(G[0]));lat=G[0][i]+rng.uniform(-.25,.25);lon=G[1][i]+rng.uniform(-.25,.25)
   origin=rng.uniform(180,5220);block=rng.random()<.25;seed=rng.integers(2**32)
   for snr in [4.,5.5,8.]:
    x,meta=syn.inject_synthetic_event_into_day(d,lat,lon,origin,snr,np.random.default_rng(seed),8.,block)
    es=features(x)
    for label,t0 in [('hint',np.arange(origin-150,origin+150.1,2)),('fixed',t[np.abs(t-origin)<=150]),('full',t)]:
     a=result(score(es,t0));near=int(a['passed'] and abs(lat-a['lat'])<=.5 and abs(origin-a['t'])<=30)
     results.append(dict(day=day,hour=hr,snr=snr,mode=label,block=int(block),true_lat=lat,true_lon=lon,true_t=origin,**a,near=near,xyz=int(near and abs(lon-a['lon'])<=1)))
  print(date,len(quiet),len(results),flush=True)
  wr('control_inputs',inputs);wr('noise',quiet);wr('trials',results)
if __name__=='__main__':
 target()
 if len(sys.argv)>1:analyse(Path(sys.argv[1]))
