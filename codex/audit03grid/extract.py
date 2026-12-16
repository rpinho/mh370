from samples import waveform
"""Optional extract from local March archive. The derived matching table and station metadata suffice without the long waveform archive."""
from pathlib import Path
import json,sys,csv
import numpy as np
import obspy as o
def wr(stem,rows):
 with open(stem+'.csv','w')as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':
 d=Path(sys.argv[1]);raw=d/'raw';time=o.UTCDateTime(2014,3,8)
 chans={};out=[]
 for sta in json.load(open('data/stations_used.json')):
  p=raw/sta
  st=o.read(p/'2014-03-08.mseed',starttime=time,endtime=time+5400)
  tr=st[0];chans[tr.id]=sta
  print(tr.id,len(st),len(st.get_gaps()),flush=True)
  npz=np.load(d/f'out/feat_{sta}.npz')
  out.append(dict(site=sta,id=tr.id,fs=tr.stats.sampling_rate,segments=len(st),gaps=len(st.get_gaps()),P_valid=np.isfinite(npz['ZP'][604800:612000]).mean(),T_valid=np.isfinite(npz['ZT'][604800:612000]).mean()))
 wr('network',out)
 matches=[]
 for s in json.load(open('data/station_manifest.json')):
  if s['status']!='ok':continue
  tr=waveform('data/'+s['mseed_file'])[0];site='.'.join(tr.id.split('.')[:2])
  r=dict(id=tr.id,site=site,match=tr.id in chans,n=0,unequal='',dt_ms='')
  if tr.id in chans:
   st=o.Stream()
   for day in ['07','08']:st+=o.read(raw/site/('2014-03-'+day+'.mseed'),starttime=time-1801,endtime=time+5401)
   st.merge(method=1);st.trim(tr.stats.starttime,tr.stats.endtime)
   a=st[0];assert a.id==tr.id and a.stats.sampling_rate==tr.stats.sampling_rate
   r.update(n=len(a),unequal=int(np.count_nonzero(a.data!=tr.data)),dt_ms=(a.stats.starttime-tr.stats.starttime)*1000)
  matches.append(r)
 wr('matches',matches)
