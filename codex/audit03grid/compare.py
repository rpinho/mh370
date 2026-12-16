from wave import *
from landcheck import old
from scipy.optimize import minimize_scalar
import island_grid as ig
def seconds(s):
 a,b,c=map(int,s.split(':'));return a*3600+b*60+c
def asclock(x):
 x=int(round(x));return f'{x//3600:02}:{x//60%60:02}:{x%60:02}'
def rows():
 out=[]
 for i,line in enumerate(open('data/rows.txt')):
  v=[s.strip(' *\n`')for s in line.split('|')]
  s=next(k for k in source['stations']if k['id']==v[0]);g=s['arc7_geometry']
  row=dict(line=i+26,id=v[0],dist_printed=float(v[2].replace(',','')),dist_saved=g['dist_ref_35p6S_km'])
  for k,name in enumerate(['p','t']):
   a,b=[o.UTCDateTime(t).timestamp-time for t in g[name+'_window_utc']]
   u,w=map(seconds,v[3+k].split('–'))
   row.update({name+'_printed':v[3+k],name+'_saved':asclock(a)+'–'+asclock(b),name+'_start_delta':a-u,name+'_end_delta':b-w})
  for k,name in enumerate(['body_0p5_2hz','t_phase_1_5hz','t_phase_2_10hz']):
   r=float(v[5+k].split(' ')[0].strip('*'))
   row['maxdiff_'+str(k)]=s['bands'][name]['max_stalta_in_arc7_window']-r
  out.append(row)
 wr('report_rows',out)
 for k in ['p_start_delta','p_end_delta','t_start_delta','t_end_delta','maxdiff_0','maxdiff_1','maxdiff_2']:
  a=np.abs([r[k]for r in out]);print(k,sum(a>(1 if 'delta'in k else .001)),min(a),max(a))
def geo():
 ya,xa,t=ig.build_7th_arc_grid()
 geo=[];onset=[]
 z=np.load('rebeam.npz')
 for label,Y,X in [('study3',lat,arc(lat)),('land',*old['pts'].T)]+[('island'+str(int(a)),ya[t==a],xa[t==a]) for a in (41,42,43)]:
  for j,(y,x) in enumerate(zip(Y,X)):
   flat=G.inv(x,y,ref(y),y)[2]/1000
   f=lambda a:G.inv(x,y,ref(a),a)[2]/1000
   dist=min(f(y),minimize_scalar(f,bounds=(max(-40.,y-3),min(-20.,y+3)),method='bounded').fun)
   geo.append(dict(label=label,y=y,x=x,reference=ref(y),east_km=flat*np.sign(x-ref(y)),nearest_segment_km=dist))
  if label=='land':dt=z['refT']-old['ttT'];dp=z['refP']-old['ttP']
  elif label=='study3':
   dd=(distances(Y,ref(Y))-distances(Y,X)).T
   dt=dd/1.48;dp=dd/8
  else:
   tt=ig.compute_tphase_travel_times(Y,X)[0][:,:4]
   dt=ig.compute_tphase_travel_times(Y,ref(Y))[0][:,:4]-tt;dp=np.zeros_like(dt)
  for j,y in enumerate(Y):
   onset.append(dict(label=label,y=y,Tmax=max(abs(dt[j])),Tmin_shift=min(dt[j]),Tmax_shift=max(dt[j]),min_worst_common=np.ptp(dt[j])/2,Pmax=max(abs(dp[j]))if 'island'not in label else ''))
  print(label,'km east',np.round(np.percentile([r['east_km']for r in geo if r['label']==label],[0,50,100]),2),'km nearest',max(r['nearest_segment_km']for r in geo if r['label']==label),'max T/P',abs(dt).max(),abs(dp).max())
 wr('lines',geo);wr('times',onset)
 vals=distances(lat,ref(lat))-distances(lat,arc(lat))
 for i,s in enumerate(sites):print(s['id'],round(np.max(abs(vals[i]))/1.48,1))
def island():
 data=json.load(open('data/island.json'))['detectors']['c']
 a=[];n=0;h=0
 for key,q in data['recall_by_snr'].items():
  k=q['n'];x=round(q['recall_at_full90m_p1e3']*k)
  if float(key)>=4:n+=k;h+=x
  a.append(dict(snr=key,n=k,above_long=x,above_short=round(q['recall_at_300s_p1e3']*k)))
 print(n,h,h/n)
 assert h/n==data['recall_snr_ge_4_at_full90m']
 wr('island_recall',a)
if __name__=='__main__':rows();geo();island()
