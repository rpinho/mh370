from summarize import *
def audit():
 trials=read('trials');noise={key(x):x for x in read('noise')};coords=G[:2]
 M=[];A=[]
 for level in ['4.0','5.5','8.0']:
  t={key(r):r for r in trials if r['snr']==level and r['mode']=='hint'}
  f=[r for r in trials if r['snr']==level and r['mode']=='full']
  for r in f:
   h=t[key(r)];n=noise[key(r)]
   if r['passed']!=h['passed']:
    A.append(dict(day=r['day'],hour=r['hour'],snr=level,hint=h['passed'],full=r['passed'],near=r['xyz'],err_t=abs(float(r['true_t'])-float(r['t'])),same_noise_peak=int((r['t'],r['lon'])==(n['t'],n['lon'])),noise_pass=n['passed']))
  for flag in ('all','0','1'):
   a=[r for r in f if r['passed']=='1' and (flag=='all' or r['block']==flag)]
   tt,lat,lon=[np.array([abs(float(r[q])-float(r['true_'+q]))for r in a])for q in ('t','lat','lon')]
   M.append(dict(snr=level,block=flag,passed=len(a),med_t=np.median(tt),med_y=np.median(lat),med_x=np.median(lon),far150=sum(tt>150),far300=sum(tt>300),two=sum(x['hits']=='2' for x in a)))
 wr('changes',A);wr('errors',M)
def check(root):
 from obspy.taup import TauPyModel
 m=TauPyModel('iasp91')
 q=[]
 for r in read('noise'):
  if r['passed']=='0':continue
  date='2014-03-'+r['day'].zfill(2);traces=read_day(root,date,[])
  start=ob.UTCDateTime(date)+int(r['hour'])*3600+60
  d={s.code:raw(tr,start,8400,s.scale)for s,tr in zip(syn.STATIONS,traces)}
  e=features(d);z=score(e,np.arange(0.,5401.,2));idx=z['best_node_idx'];bank=precompute_station_ncc_bank(e[0])
  assert abs(z['max_score']-float(r['score']))<1e-6
  for k,s in enumerate(syn.STATIONS):
   w=np.argmin(abs(np.array(TEMPLATE_CODA_WIDTHS_S)-(8.+.004*TT[1][idx,k])))
   u=z['best_t0']+TT[0][idx,k];c=round(u*2);l=slice(c-6,c+7)
   n=bank[k,w,l].max();a=e[0][k,l].max()
   time=start+u;v=[]
   for ev in csv.DictReader(open('catalog.csv')):
    t=ob.UTCDateTime(ev['time']);dt=time-t
    if dt<0 or dt>2500:continue
    dist=ob.geodetics.locations2degrees(s.lat,s.lon,float(ev['latitude']),float(ev['longitude']))
    for p in m.get_travel_times(float(ev['depth']),dist,phase_list=['P','p','Pn','S','s','Sn','Pdiff','Sdiff']):
     v.append((abs(dt-p.time),ev['id'],ev['mag'],p.name,round(dt-p.time,1)))
   closest=min(v)if v else (0,'','','','')
   q.append(dict(day=date,station=s.code,arrival=str(time),ncc=n,env_z=a,pass_both=int(n>=.35 and a>=2),score=z['per_station_scores'][k],event=closest[1],mag=closest[2],phase=closest[3],delta=closest[4]))
 wr('background_peaks',q)
if __name__=='__main__':
 audit()
 if len(sys.argv)>1:check(Path(sys.argv[1]))
