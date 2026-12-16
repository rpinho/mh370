from samples import waveform
from extract import *
from obspy.signal.trigger import recursive_sta_lta,trigger_onset
from obspy.geodetics import gps2dist_azimuth
from landcheck import ref
from pyproj import Geod
d=Path('data')
sites=[v for v in json.load(open(d/'station_manifest.json'))if v['status']=='ok']
source=json.load(open('benchmark.json'))
time=o.UTCDateTime('2014-03-08').timestamp
lat=np.arange(-25,-40.01,-.5)
G=Geod(ellps='WGS84')
def arc(y):
 u=np.radians(y);a,b=np.radians([-1.64,42.91])
 return np.round(64.53+np.degrees(np.arccos((np.cos(b)-np.sin(a)*np.sin(u))/(np.cos(a)*np.cos(u)))),3)
def distances(Y,X):
 return np.array([G.inv(X,Y,np.full(len(X),q['longitude']),np.full(len(Y),q['latitude']))[2]*.001 for q in sites])
def load(q,filename=None):
 raw=waveform(d/q['mseed_file']) if filename is None else o.read(str(filename))
 assert len(raw)==1 and not raw.get_gaps()
 tr=raw[0];inv=o.read_inventory(str(d/q['xml_file']))
 assert tr.id==q['id'].replace('--','')
 for ts in [tr.stats.starttime,tr.stats.endtime]:inv.get_response(tr.id,ts)
 f=tr.stats.sampling_rate;v=tr.data.copy()
 tr.detrend('demean').detrend('linear').taper(max_percentage=.01,type='hann')
 tr.remove_response(inventory=inv,output='VEL',pre_filt=(.05,.1,min(.425*f,16.),min(.475*f,19.)),zero_mean=True)
 return v,tr
def band(tr,a,b):
 return tr.copy().filter('bandpass',freqmin=a,freqmax=min(b,tr.stats.sampling_rate*.425),corners=4,zerophase=True).data
def mad(x):return 1.4826*np.median(abs(x-np.median(x)))
def window(t,v):
 dt=30 if v==8 else 60
 return 1177+t.min()/v-dt,1177+t.max()/v+180+dt
bands=dict(P=(1,2.5,'body_1p0_2p5hz'),label=(.5,2,'body_0p5_2hz'),T=(1,5,'t_phase_1_5hz'),high=(2,10,'t_phase_2_10hz'))
def readall():
 stats=[];rows=[];C={k:[]for k in bands}
 orig=distances(lat,arc(lat));alt=distances(lat,ref(lat))
 for i,q in enumerate(sites):
  raw,tr=load(q);tm=tr.times('timestamp')-time;fs=int(tr.stats.sampling_rate)
  stats.append(dict(id=q['id'],rate=fs,n=len(raw),start_s=tm[0],last_s=tm[-1],min=raw.min(),max=raw.max(),min_hits=sum(raw==raw.min()),max_hits=sum(raw==raw.max()),identical_pairs=sum(np.diff(raw)==0),valid=np.isfinite(tr.data).all()))
  for name,(a,b,key) in bands.items():
   x=band(tr,a,b);f=10 if name in ('T','high') else 5;v=1.48 if f==10 else 8.
   c=recursive_sta_lta(x,fs*f,fs*f*12)
   C[name].append(np.interp(np.arange(-1800,5400),tm,c).clip(0,10))
   h=source['stations'][i]['bands'][key];noise=mad(x[(tm>=-1800)&(tm<0)])
   assert abs(noise/h['baseline_robust_rms_mps']-1)<.00051
   for tag,tt in [('published',orig),('reference',alt)]:
    t0,t1=window(tt[i],v);m=(tm>=t0)&(tm<=t1);maxs=c[m].max()
    if tag=='published':assert abs(maxs-h['max_stalta_in_arc7_window'])<.0051
    segments=trigger_onset(c,3.5,1.5)
    peaks=[j+np.argmax(c[j:k+1])for j,k in segments]
    picks=[round(tm[j],3) for j in peaks if t0<=tm[j]<=t1]
    rows.append(dict(id=q['id'],band=name,geometry=tag,low=a,high=min(b,fs*.425),start=t0,end=t1,clipped=max(0,t1-tm[-1]),noise_nm_s=noise*1e9,window_ratio=mad(x[m])/noise,peak=maxs,triggers=len(picks),times=' '.join(map(str,picks))))
 wr('coverage',stats);wr('triggers',rows)
 return {k:np.array(v)for k,v in C.items()}
def beam(C,tt,start,end,step):
 origins=np.arange(start,end+1,step)
 ix=np.rint(tt).astype(int)[:,:,None]+origins+1800
 ok=(ix>=0)&(ix<7200)
 val=np.where(ok,C[np.arange(len(C))[:,None,None],ix.clip(0,7199)],0)
 n=ok.sum(0)
 avg=val.sum(0)/n
 i,j=np.unravel_index(avg.argmax(),avg.shape)
 return dict(peak=avg[i,j],mean=avg.mean(),std=avg.std(),lat=lat[i],t=origins[j],valid=n[i,j],n3=sum(val[:,i,j]>=3),invalid_pairs=np.count_nonzero(~ok))
def stack(C):
 out=[]
 for tag,X in [('published',arc(lat)),('reference',ref(lat))]:
  for name in ['P','label','T']:
   tt=distances(lat,X)/(1.48 if name=='T' else 8)
   for drop in ['none','10','00']:
    keep=np.array([drop=='none'or not q['id'].startswith('IU.NWAO.'+drop)for q in sites])
    q=beam(C[name][keep],tt[keep],1140,1500,5);r=beam(C[name][keep],tt[keep],-1500,-900,10)
    n=beam(C[name][keep],tt[keep],-1500,-1140,5)
    if tag=='published'and drop=='none'and name!='label':
     src=source['stack']['p_wave'if name=='P'else 't_phase']
     assert abs(q['peak']-src['search_stack_max'])<.00051 and abs(r['peak']-src['null_baseline_stack_max'])<.00051
    out.append(dict(geometry=tag,band=name,omit=drop,**q,nullmax=r['peak'],equalgrid=n['peak'],detected=int(q['n3']>=3 and q['peak']>max(2.2,r['peak']*1.15))))
 wr('stack',out)
if __name__=='__main__':stack(readall())
