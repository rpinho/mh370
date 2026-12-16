from extract import *
def read(stem):return list(csv.DictReader(open(stem+'.csv')))
def run():
 a=read('matches')
 assert sum(i['match']=='True'for i in a)==9 and all(i['unequal']=='0'and float(i['dt_ms'])==0 for i in a if i['match']=='True')
 assert len(set(i['site']for i in a))==13
 assert all(x['valid']=='True'and x['min_hits']==x['max_hits']=='1' for x in read('coverage'))
 assert len(read('triggers'))==112 and all(float(x['clipped'])==0 for x in read('triggers'))
 assert all(v['detected']=='0'for name in ['stack','fine_target']for v in read(name))
 for i in read('triggers'):
  if i['band']!='high':assert i['triggers']=='0'
 a=[v for v in read('between_trials') if v['truth']=='between'];b=read('fine_trials')
 assert len(a)==len(b)==360 and all(all(x[k]==y[k] for k in ('true_lat','true_time','jitter','grid')) for x,y in zip(a,b))
 assert len(read('validation_trials'))==1620
 from wave import load,band,sites,time,recursive_sta_lta
 import obspy as o
 from landcheck import ref
 ts=np.arange(-1800,5400);curves=[]
 for q in sites:
  raw,tr=load(q);fs=int(tr.stats.sampling_rate)
  c=recursive_sta_lta(band(tr,1.,5.),10*fs,120*fs)
  curves.append(np.interp(ts,tr.times('timestamp')-time,c).clip(0,10))
 saved=next(v for v in read('fine_target')if v['grid']=='reference')
 arr=np.array(curves);vals=[]
 for y in np.linspace(-25,-40,301):
  shift=np.array([round(o.geodetics.gps2dist_azimuth(y,ref(y),q['latitude'],q['longitude'])[0]/1480)for q in sites])
  vals.append(arr[np.arange(14)[:,None],shift[:,None]+np.arange(2940,3301)].mean(0))
 assert abs(np.max(vals)-float(saved['peak']))<1.e-9
 print('checked',len(curves),np.max(vals))
if __name__=='__main__':run()
