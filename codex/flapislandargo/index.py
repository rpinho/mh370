import csv,gzip,math
from pathlib import Path
from collections import defaultdict,Counter
raw=Path('../../flapargo/raw')
def rows(label):
 with gzip.open(raw/f'ar_index_global_{label}.gz','rt')as f:
  for s in f:
   if s.startswith(('#','file,')):continue
   yield s.rstrip().split(',')
def possible(lat1,lat0,lon1,lon0):
 if not all([lat1,lat0,lon1,lon0]):return True
 for x,y in [(55.53,-21.12),(57.55,-20.25)]:
  if float(lat1)>=y-.94 and float(lat0)<=y+.94 and float(lon1)>=x-1.01 and float(lon0)<=x+1.01:return True
 return False
def key(f):return '/'.join(f.split('/')[:2])
if __name__=='__main__':
 candidates={f:key(f) for f,a,b,c,d,*_ in rows('traj') if possible(a,b,c,d)}
 choices=set(candidates.values());stats=defaultdict(list);near=set();closer=set()
 for f,t,y,x,*_ in rows('prof'):
  if key(f) in choices and t:stats[key(f)].append(t)
  if not '20140901'<=t<'20151001' or not x or not y:continue
  if 52.5<float(x)<60.5 and -24<float(y)<-17:near.add(key(f))
  if possible(y,y,x,x):closer.add(key(f))
 with open('selection.csv','w')as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['path','earliest','latest','adjacent_profile','bbox_profile','pick'])
  for path,k in sorted(candidates.items()):
   dates=stats[k]
   pick=not dates or (min(dates)<'20151001' and max(dates)>='20140901')
   w.writerow([path,min(dates,default=''),max(dates,default=''),int(k in near),int(k in closer),int(pick)])
 print(len(candidates),len(choices),'near',len(near),'bbox',len(closer),closer-choices)
