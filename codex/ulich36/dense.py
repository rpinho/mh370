from test import *
import test
from reach import march
import itertools
def second(t,ranges,lo,hi):
 # Intervals plus lower/upper speed caps. All pairs of epochs constrain each other by triangle inequality.
 for row in itertools.product(*ranges):
  L=np.array([0.]+[r[0]for r in row]);H=np.array([0.]+[r[1]for r in row])
  diff=np.subtract.outer(np.r_[0,t],np.r_[0,t])
  if np.all(np.subtract.outer(L,H)<=np.where(diff>=0,diff*hi,diff*lo)+.000001):return True
 return False
def main():
 rng=np.random.default_rng(679)
 ts=np.arange(1,7)
 for j in range(4096):
  z=np.cumsum(rng.uniform(370,570,6));low=z-rng.uniform(1,30,6)
  r=[[(l,u)] for l,u in zip(low,z)]
  r[0].append((460,470))
  assert second(ts,r,390.,540.)==(march(ts,r,390.,540.) is None)
 first=list(csv.DictReader(open('early.csv')))
 assert float(first[0]['logged'])==12560 and float(first[2]['logged'])==12520
 rows=[];T=np.r_[hours,t1]-t0
 for feet in [30000,38000,42000]:
  test.h=feet*.3048
  for lat100 in range(-3300,-4001,-5):
   lat=lat100/100;lon=brentq(lambda x:tof(t1,x,lat)-18400.,72.,106.)
   a,d=path(plane,(lon,lat))
   def fun(t,v,q):return tof(t,*g.fwd(*plane,a,q)[:2])-v
   q=np.linspace(0,d,70)
   u,v,_=g.fwd(np.full_like(q,plane[0]),np.full_like(q,plane[1]),np.full_like(q,a),q)
   for sigma in [29,58]:
    ranges=[]
    for t,b in zip(hours,bto):
     values=tof(np.full_like(q,t),u,v)-b
     assert np.min(np.diff(values,n=2))>0
     f=lambda x:fun(t,b,x)
     m=minimize_scalar(f,bounds=(0.,d),method='bounded').x
     ints=[]
     for e in (0.,d):
      if f(m)>sigma or f(e)<-sigma:continue
      lower=m if f(m)>=-sigma else brentq(lambda x:f(x)+sigma,m,e)
      upper=e if f(e)<=sigma else brentq(lambda x:f(x)-sigma,m,e)
      ints.append(tuple(sorted([lower/K,upper/K])))
     ranges.append(ints)
    ranges.append([(d/K,d/K)])
    result={}
    for tag,lo,hi in [('wide',390,540),('mid',440,510),('narrow',460,500)]:
     passed=march(T,ranges,lo,hi)is None
     assert second(T,ranges,lo,hi)==passed
     result[tag]=int(passed)
    rows.append(dict(ft=feet,lat=lat,lon=lon,window=sigma,**result))
 out('dense',rows)
 for hgt in [30000,38000,42000]:
  for w in [29,58]:
   for band in ['wide','mid','narrow']:
    a=[r['lat']for r in rows if r['ft']==hgt and r['window']==w and r[band]]
    print(hgt,w,band,len(a),max(a)if a else '',min(a)if a else '')
if __name__=='__main__':main()
