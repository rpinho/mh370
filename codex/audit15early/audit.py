import json,csv,math
from pathlib import Path
from scipy.integrate import solve_ivp
import numpy as np
from b777_fuel import RealAtmosphere2014,GAMMA_AIR,R_AIR
from trajectory_bto import RADAR_T_SEC as start,R_EARTH_MEAN_KM,predict_bfo_hz,predict_bto_us,_ground_vel_from_steering
import early
atm=RealAtmosphere2014()
tracks=json.load(open('data/tracks.json'))
controls=list(csv.DictReader(open('best.csv')))
tag='image_35.6S'
def secs(v):
 h,m,s=map(float,v.split('T')[-1].strip('Z').split(':'))
 return h*3600+60*m+s
times=start+early.clock
measure=early.M
raw=list(csv.DictReader(open('early_log.csv')))
first=[r for r in raw if not int(r['continue_flag'])]
assert len(first)==len(measure)==8
for a,b,t in zip(first,measure,times):
 assert a['t']==b['clock'] and a['bfo']==b['freq_Hz'] and a['bto']==b['raw_us'] and b['channel'].startswith(a['ch']) and abs(secs(a['t'])-t)<1e-7
assert list(early.col('adjust_us'))==[-4600,-39100,0,0,0,0,5000,0]
assert len(controls)==25
earliest=min(secs(tracks[tag]['hold_start_utc'])+float(r['entry_delay'])-180 for r in controls)
assert earliest>times[-1] and all(secs(v['hold_start_utc'])-240>times[-1]for v in tracks.values())
freq=early.col('freq_Hz')
starts={'published':(6.5,96.5),'alt1':(6.65,96.34),'alt2':(6.5,96.35),'early':(6.5770,96.3423)}
def score(course,origin,dt=0,limit=10):
 def velocity(t,pos):
  u,v,T,_=atm.sample(t,350,*pos)
  return _ground_vel_from_steering('const_true_track',course,.84*math.sqrt(GAMMA_AIR*R_AIR*T),u,v,0.)[:2]
 def move(t,p):
  e,n=velocity(t,p)
  return np.degrees([n,e/np.cos(np.radians(p[0]))])/(1000*R_EARTH_MEAN_KM)
 z=solve_ivp(move,[start+dt,times[-1]],origin,t_eval=times,max_step=limit,method='DOP853',rtol=1e-10,atol=1e-10)
 assert z.success
 ve=np.array([velocity(t,p) for t,p in zip(times,z.y.T)])
 bto=np.array([predict_bto_us(t,*p,35000)for t,p in zip(times,z.y.T)])
 bfo=np.array([predict_bfo_hz(t,*p,35000,*v)for t,p,v in zip(times,z.y.T,ve)])
 pt=z.y[::-1]
 bto2=early.bto(pt,35000*.3048)
 bfo2=early.bfo(pt,35000*.3048,course,np.linalg.norm(ve,axis=1)/early.k)
 return z.y.T, bto-early.obs,bfo-freq,bto-bto2,bfo-bfo2
def save(k,a):
 with open(k+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=a[0]);w.writeheader();w.writerows(a)
def run():
 lines=[];summary=[]
 for k,x in tracks.items():
  for name,origin in starts.items():
   for dt in [-30,0,30]:
    p,bt,bf,bt2,bf2=score(x['pre_track_deg'],origin,dt)
    warm=bf-bf[1]*np.exp(-(times-times[1])/54.2)
    warm[0]=np.nan
    common=dict(branch=k,origin=name,start_shift=dt)
    for j,b in enumerate(measure):
     lines.append(dict(**common,utc=b['clock'],channel=b['channel'],lat=p[j,0],lon=p[j,1],timing_error=bt[j],frequency_error=bf[j],warm_error=warm[j],timing_method_delta=bt2[j],frequency_method_delta=bf2[j]))
    for db in [-20,0,20]:
     r=bt+db
     standard=r[[5,7]]
     summary.append(dict(**common,bias=db,peak28=max(abs(standard)),peak27=max(abs(r[2:5])),max_r1200=max(abs(r[[2,3,4,5,7]])),span_r1200=np.ptp(r[[2,3,4,5,7]]),mean28=np.mean(standard),level28=max(abs(bf[[5,7]])),warm28=max(abs(warm[[5,7]]))))
    if name=='published' and dt==0:
     print(k,'R28',np.round(bt[[5,7]],2),'delta Hz',np.round(bf[[5,7]],2),'warm',np.round(warm[[5,7]],2))
     if k==tag:
      print('main',np.round(bt,2),np.round(bf,2),np.round(warm,2),np.round(bt2,4),np.round(bf2,4))
      pm,bm,fm,_,_=score(x['pre_track_deg'],origin,dt,1)
      assert max(abs(bm-bt))<.001 and max(abs(fm-bf))<.001
 save('residuals',lines);save('sensitivity',summary)
 print('time until change',earliest-times[-1])
 print('largest code differences',*[max(abs(r[key]) for r in lines)for key in ['timing_method_delta','frequency_method_delta']])
 for name in starts:
  a=[r for r in summary if r['origin']==name and r['branch']==tag]
  print(name,[(r['start_shift'],round(r['mean28'],1),round(r['peak27'],1),round(r['span_r1200'],1)) for r in a if not r['bias']])
if __name__=='__main__':run()
