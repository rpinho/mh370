from descent import *
import evaluate
from scipy.optimize import brentq
from functools import lru_cache
def path_for(q,dt=1):
 ts=np.unique(np.r_[fr.events,np.arange(fr.start,67800.,dt),np.arange(67800.,fr.anchor+121,10*dt),np.arange(fr.anchor-780,fr.anchor+121,1.)])
 return fr.immediate.bridge(ts,q['fl'],q['mach'],q['steer'],q['turn'],'bridge')
def cut(p,stop):
 j=np.searchsorted(p['ts'],stop)
 if stop==p['ts'][j]:return p
 return {k:np.r_[v[:j],stop if k=='ts' else np.interp(stop,p['ts'],v)] for k,v in p.items()}
def run():
 tests=[];starts2=[];ranges=[]
 for kind,q,original in fr.cases():
  if kind!='direct':break
  od=next(v for v in read('stock') if v['mode']=='bridge' and v['id']==q['id'])
  for dt in (1.,.5):
   p=path_for(q,dt)
   @lru_cache(None)
   def fuel(sec):
    stop=fr.anchor+120-sec
    return evaluate.fuel(cut(p,stop),stop)
   for key in ['polar500','curve','linear','distance']:
    root=brentq(lambda s:fuel(s)[key],0.,890.,xtol=.0001)
    assert abs(fuel(root)[key])<.001 and abs(od[key]-fuel(120)[key])<.25
    row=dict(id=int(q['id']),dt=dt,model=key,margin120=fuel(120)[key],duration=root,error_kg=fuel(root)[key],**{'margin'+str(v):fuel(v)[key]for v in [60,90,150,180]})
    tests.append(row);print(*list(row.values())[:5],flush=True)
    if key=='polar500'and dt==.5:
     for name in ['R1','R2']:starts2.append(startrow(q,p,name,root))
    # Scale both consumption and dynamic mass. Hold the assumed 18:28 stock constant.
    if dt==.5:
     for sec in (90,120,150):
      stop=fr.anchor+120-sec
      scale=brentq(lambda a:evaluate.fuel(cut(p,stop),stop,a)[key],.90,1.10)
      ranges.append(dict(id=int(q['id']),model=key,sec=sec,scale=scale))
 wr('fuel',tests);wr('multipliers',ranges);wr('exhaust',starts2)
def timed():
 rows=[];subsets=[]
 for s in read('exhaust'):
  l,a,b=sc.settings().T;span=2*(a-l)*sc.end/(b-a)
  ii=np.flatnonzero(span<=s['sec']-12)
  z=batch(s,ii,.5);q=counts(s,z)
  print(*q.values(),flush=True);rows.append(q)
  for j in np.flatnonzero(z['kin'] & (z['lim']<=1)):
   subsets.append({k:s[k] for k in ('id','w','sec')}|{k:v[j]for k,v in z.items()})
 wr('timed',rows)
 if subsets:wr('timed_paths',subsets)
if __name__=='__main__':run();timed()
