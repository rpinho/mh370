import csv
from test import *
def march(t,intervals,minimum,maximum):
 last=0.;survive=[(0.,0.)]
 for epoch,candidates in zip(t,intervals):
  new=[]
  for u,v in survive:
   for a,b in candidates:
    lo=max(u+minimum*(epoch-last),a);hi=min(v+maximum*(epoch-last),b)
    if lo<=hi:new.append((lo,hi))
  if not new:return epoch
  last=epoch;survive=new
 return None
def main():
 rng=np.random.default_rng(426)
 t=np.arange(1,7)
 for i in range(4096):
  v=rng.uniform(390,540,6);qq=np.cumsum(v)
  arr=[[(z-1,z+1)] for z in qq]
  assert not march(t,arr,390,540)
  arr[3]=[(qq[3]+1000,qq[3]+1001)]
  assert march(t,arr,390,540)==4
  arr[3].append((qq[3]-1,qq[3]+1));assert not march(t,arr,390,540)
 S=list(csv.DictReader(open('speeds.csv')))
 outrows=[]
 for q in csv.DictReader(open('lines.csv')):
  w=[i for i in S if i['source']==q['source']and i['kind']==q['kind']and i['end_y']==q['end_y']]
  times=np.r_[hours,t1]
  intervals=[[(float(i['low_kt'])*(t-t0),float(i['high_kt'])*(t-t0))for i in w if float(i['t'])==t and i['branch']!='none']for t in times]
  # Final position fixed to the marker, hence intersect the last interval with the specified endpoint.
  final=float(q['speed_kt'])*(t1-t0)
  intervals[-1]=[(final,final)] if any(u<=final<=v for u,v in intervals[-1])else []
  fails=[march(times-t0,intervals,v,u)for v,u in [(390,540),(440,510),(460,500)]]
  outrows.append(dict(source=q['source'],kind=q['kind'],latitude=q['end_y'],broad=fails[0],medium=fails[1],narrow=fails[2]))
 out('reach',outrows)
if __name__=='__main__':main()
