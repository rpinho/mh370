"""Reintegrate with smaller steps, exact events, alternative derivatives and a second frequency implementation."""
from joint import *
def verify():
 c=read('calls');tm=np.array([clock(q['utc'])for q in c])
 hand=68400.+np.array([2462.906,6064.904,9686.905,13281.906,18659.928])
 sels=np.r_[hand,tm];obs=np.r_[111.,141.,168.,204.,252.,[x['hz']for x in c]]
 target=read('late')
 path.events=np.unique(np.r_[events,sels])
 path.change=70020.
 path.prefix.cache_clear()
 rows=[]
 for kind,q,p in cases():
  if kind=='direct':
   ts=np.unique(np.r_[path.events,np.arange(start,67800.,.25),np.arange(67800.,anchor+60,2.5)])
   p=immediate.bridge(ts,q['fl'],q['mach'],q['steer'],q['turn'],'bridge')
  else:
   tag=addcase(q['family'],q['hold'])
   p=path.route(tag,q['rate'],q['mode'],.25,q['fl'],q['mach'],q['steer'],q['dur'],q['delay'])
  for name in ['native','R1','R2']:
   z=p if name=='native' else corrected(p,name,.05)
   a=timing(z,hand)-t.BTO_ARC_OBS_US[1:6];b=freq(z,sels)-obs
   j=[x for x in target if x['height']==name and q['id']==x['id']]
   assert len(j)==85
   row=dict(kind=kind,id=q['id'],height=name,max_us=max(abs(a-[x['us']for x in j[:5]])),max_hz=max(abs(b-[x['hz']for x in j])),peak_us=max(abs(a)),minimum_late_hz=np.ptp(b)/2,minimum_pair_hz=np.ptp(b[[0,1,2,3,4,5,-1]])/2)
   rows.append(row)
 wr('fine',rows)
 print('fine',max(x['max_us']for x in rows),max(x['max_hz']for x in rows))
 for x in rows[:6]:print(x)
if __name__=='__main__':verify()
if __name__=='__main__':
 for r in read('fine'):
  assert r['max_us']<.002 and r['max_hz']<.001
  if r['kind']=='direct':assert r['minimum_late_hz']>7
