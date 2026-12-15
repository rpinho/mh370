from pathlib import Path
import csv,os,numpy as np
from pyproj import Geod
g=Geod(ellps='WGS84')
def read(f):return list(csv.DictReader(open(f+'.csv')))
root=Path(os.environ['MH_ROOT'])
a=read('checked');b=read('mapped');y=read(str(root/'powerwater/mapped'));h=read('flight')
assert len(a)==262 and len(b)==399 and len(y)==105 and len(h)==1310
assert all(int(r['hot']) and not int(r['cold_tight']) and float(r['err_m'])<.01 for r in a)
assert max(float(r['err'])for r in h)<.03
assert all(r['display_1km']=='136'and r['atsb_1km']=='136' and r['dt_vector_1km']=='136' for r in b)
def pts(d):return np.array([(float(r['lon']),float(r['lat']))for r in d])
def ranges(p,q):
 x=np.repeat(pts(p),len(q),0)
 z=np.tile(pts(q),(len(p),1))
 return g.inv(*x.T,*z.T)[2].reshape(len(p),len(q))/1000
def show(tag,vals):
 print(tag,np.round(np.percentile(vals,[0,25,50,75,100]),3))
r=ranges(b,y)
show('new to old km',r.min(1));show('old to new km',r.min(0));print('new within km',*[np.sum(r.min(1)<=t)for t in [1,5,10]])
show('time s',[float(p['time']) for p in b])
for mode in ['left','right','recover']:
 t=[p for p in b if p['mode']==mode];w=[p for p in y if p['mode']==mode];assert len(t)==133
 show(mode,ranges(t,w).min(1))
l=[p for p in b if p['mode']=='left'];rt=[p for p in b if p['mode']=='right']
assert [i['i']for i in l]==[i['i'] for i in rt]
show('paired left right km',ranges(l,rt).diagonal())
ids={int(r['i'])for r in l}
assert len(ids)==133
for val in [17,20,30,40,50,60,70,80,100]:
 ii={j for j,p in enumerate(a)if float(p['ack_min'])<=val<=float(p['ack_max'])}
 print('offset',val,len(ii),len(ii&ids))
for key in ['sink0','sink1','h1','ack_min','ack_max']:show(key,[float(r[key]) for j,r in enumerate(a) if j in ids])
p=read('profiles')
for r,x in zip(p,a):
 assert r['id']==x['id'] and r['i']==x['i']
for z in [x for x in [root/'warmref/profiles.csv',Path('../../warmref/src/profiles.csv')] if x.exists()][:1]:
 assert [dict((k,t[k])for k in p[0]) for t in csv.DictReader(open(z))]==p
