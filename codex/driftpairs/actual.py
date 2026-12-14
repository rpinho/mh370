import csv,numpy as np
from datetime import datetime
from drift import integrate,load,stokes
from tests import coast
def delta(a,b):
 return (datetime.fromisoformat(a.replace('Z','+00:00'))-datetime.fromisoformat(b.replace('Z','+00:00'))).total_seconds()/86400
def off(r):
 return r['deploy_date']<=r['drogue_lost_date']<=r['time'] and r['drogue_lost_date']>'1970-01-01T00:00:00Z' and r['deploy_date']!=''
def assess(r,h):
 if r['end_date']=='':
  assert int(r['typedeath'])==0
  return [0,1,'']
 d=delta(r['end_date'],r['time'])
 near=110<=float(r['end_lon'])<=122 and -36<=float(r['end_lat'])<=-20
 code=int(r['typedeath'])
 ok=near and 0<=d<=h and code==1
 uncertain=d<0 or (d<=h and code!=1)
 return [int(ok),int(uncertain),d]
def first(records):
 by={}
 for r in records:
  i=r['ID']
  if i not in by or r['time']<by[i]['time']:by[i]=r
 return list(by.values())
def tests():
 rng=np.random.default_rng(348)
 n=4096
 dummy=dict(deploy_date='2013-07-01T00:00:00Z',drogue_lost_date='2013-10-01T00:00:00Z',time='2014-01-01T00:00:00Z',typedeath=1,end_lat=-30,end_lon=115,end_date='2014-01-22T00:00:00Z')
 assert assess(dict(dummy,end_date='',typedeath=0),150)==[0,1,'']
 assert off(dummy) and all(not off(dict(dummy,drogue_lost_date=s))for s in ('','1970-01-01T00:00:00Z','2015-01-01T00:00:00Z'))
 data=[dict(dummy,ID=i)for i in range(n)]
 bad=[dict(dummy,ID=i+n,**[dict(end_lat=-42),dict(end_lon=-115),dict(end_date='2015-05-04T00:00:00Z'),dict(typedeath=3)][i%4])for i in range(n)]
 rows=data+bad
 z=rows+[dict(d,time='2014-01-01T06:00:00Z')for d in rows]
 rng.shuffle(z)
 scores=np.array([assess(d,150)[0]for d in sorted(first(z),key=lambda a:a['ID'])])
 assert np.array_equal(scores,np.arange(n*2)<n)
 skew=abs(np.diff(rng.permutation(scores).reshape(2,n).mean(axis=1))[0])
 assert skew<.04
 assert all(d['time']==dummy['time']for d in first(z))
 print(n,'synthetic groundings and impostors, no errors. Shuffled rate gap',skew)
def read(x):
 data=csv.DictReader(open('gate%d.csv'%x))
 next(data)
 seen={}
 for r in data:
  assert x<=float(r['longitude'])<=x+6 and -35<=float(r['latitude'])<=-22
  assert int(r['typedeath']) in range(7)
  if r['end_date']:
   assert r['time']<=r['end_date'] or 0<delta(r['time'],r['end_date'])<1
   assert abs(float(r['end_lat']))<=90 and abs(float(r['end_lon']))<=180
  assert r['deploy_date']<=r['time']
  assert '1990'<=r['time']<'2025'
  key=r['ID']
  meta=tuple(r[n]for n in ['drogue_lost_date','deploy_date','typedeath','end_date','end_lat','end_lon'])
  assert seen.setdefault(key,meta)==meta
  yield r
def main():
 from pathlib import Path
 assert all(Path('gate%d.csv'%i).is_file() for i in (110,104)), 'finish file transfers before analysis'
 tests()
 base=load('ocean.npz')
 wave=stokes()[0]
 groups={}
 with open('observed.csv','w') as o,open('ids.csv','w')as i,open('hindcast.csv','w') as p:
  w,b,c=map(csv.writer,[o,i,p])
  w.writerow('x group window n wa unknown upper'.split())
  b.writerow('x ID time lat lon off code end_date end_lat end_lon hit unknown delta_days'.split())
  c.writerow('x ID time off obs150 unknown150 enddays model n hits immediate'.split())
  for x in [110,104]:
   rows=first(read(x))
   groups[x]=set(r['ID']for r in rows)
   for r in rows:
    assert not r['end_date'] or r['time']<=r['end_date']
    obs=assess(r,150)
    b.writerow([x,r['ID'],r['time'],r['latitude'],r['longitude'],int(off(r)),r['typedeath'],r['end_date'],r['end_lat'],r['end_lon'],*obs])
    if '2014-03-09'<=r['time']<'2015-03-02':
     p0=np.tile([float(r['longitude']),float(r['latitude'])],(4096,1))
     for name,opts in [('stokes',dict(wave=wave,weight=1)),('wind',dict(frac=.012))]:
      y=integrate(base,p0,150,start=delta(r['time'],'2014-03-08T00:00:00Z'),k=100,seed=370732,**opts)
      c.writerow([x,r['ID'],r['time'],int(off(r)),*obs,name,len(y),sum(coast(y)),sum(y[:,2]==0)])
   for g,fn in [('all',lambda r:1),('other',lambda r:not off(r)),('off',off),('south',lambda r:off(r) and float(r['latitude'])< -28.5),('sept_oct',lambda r:off(r) and r['time'][5:7] in ['09','10']),('later',lambda r:off(r) and r['time']>='2018')]:
    for h in [90,150,365]:
     subset=[assess(r,h)[:2] for r in rows if fn(r)]
     a,u=np.array(subset).reshape(-1,2).sum(axis=0)
     w.writerow([x,g,h,len(subset),int(a),int(u),int(a+u)])
 print('shared IDs',len(groups[110]&groups[104]))
if __name__=='__main__':main()
