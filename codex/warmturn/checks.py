from bank import *
from collections import Counter
from pyproj import Geod
from contextlib import chdir
g=Geod(ellps='WGS84')
def separation(a,b):
 return g.inv(*[float(v[k])for v in [a,b]for k in ('lon','lat')])[2]
def key(r):return int(r['i']),r['mode'],int(r['duration'])
def read(f):return {key(r):r for r in e.read(f)}
a=read('mapped.csv');r=read('refined.csv')
assert len(a)==420 and len(r)==84
b={(int(row['i']),row['mode'],60):row for row in e.read(base/'hotwater/mapped.csv')}
assert all(int(s['passed']) and abs(float(s['height']))<.00001 for s in [*a.values(),*r.values()])
orig=[separation(a[k],b[k])for k in a if k in b]
assert len(orig)==28 and max(orig)<.01
print('repeat count/max m',len(orig),max(orig))
def coords(q):return np.array([[float(v[k])for v in q.values()] for k in ('lon','lat')])
with chdir(base/'southmask'):scan=load();lab()
seen=scan(*coords(r))
assert all(int(a[k][m])==int(seen[m][j])for m in seen for j,k in enumerate(r))
print('refined max m',max(separation(a[k],s) for k,s in r.items()),'max energy error m',max(float(t['err'])for t in a.values()))
assert max(separation(a[k],s) for k,s in r.items())<3.
ids,_=choose()
for m in ['left','right']:
 d=[separation(a[i,m,0],a[i,m,120])/1e3 for i in ids]
 print(m,'0–120 s chord km',np.round([min(d),max(d)],4))
 for h in [10,20,30,40,50,59,60,61,70,80,90,100,110,120]:
  v=[a[i,m,h]for i in ids]
  print(m,h,'blank, outside historical, no sampled neighbors, neither',*[sum(int(x[j])==0 for x in v)for j in ['display','atsb','display_1km']],sum(x['display']==x['atsb']=='0' for x in v))
print('any blank',len({i for (i,m,h),x in a.items()if x['display']=='0'}))
print('display,atsb',Counter((x['display'],x['atsb'])for x in a.values()))
print('no sampled neighbors + historical',sum(x['display_1km']==x['atsb_1km']==x['display']==x['atsb']=='0'for x in a.values()))
print('flight margins M,CAS,CL,n0,n1',max(float(x['M'])for x in a.values()),max(float(x['CAS'])for x in a.values()),max(float(x['CL'])for x in a.values()),min(float(x['n_min'])for x in a.values()),max(float(x['n_max'])for x in a.values()))
rng=np.random.default_rng(8163)
duration=rng.uniform(0,120,4096)
offset=rng.uniform(-5,150,4096)
def window(t,H):
 return .5*(1-np.cos(np.pi*np.clip(np.minimum(t/12,(24+H-t)/12),0,1)))
ref=np.select([offset<0,offset<12,offset<=duration+12,offset<duration+24],[0,np.sin(np.pi*offset/24)**2,1,np.cos(np.pi*(offset-duration-12)/24)**2],0)
q=window(offset,duration)
assert max(abs(q-ref))<1e-12
probe=duration+18
assert max(abs(window(probe,duration)-.5))<1e-12
assert min(abs(window(probe,np.roll(duration,1))-.5))>1e-9
print('4096 analytic roll checks and 4096 translated durations')
