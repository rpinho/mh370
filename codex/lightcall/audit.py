from early import *
from collections import defaultdict
import itertools
rows=W.e.read('early.csv')
assert len(rows)==1016 and len({(r['i'],r['model'],r['smooth'])for r in rows})==1016
gaps=[];speeds=[]
pairs={r['i']:r for r in W.e.read(base/'displaced'/'displaced.csv')}
keep=defaultdict(set)
for r in rows:
 v=lambda k:float(r[k])
 u=pairs[r['i']]
 p=v('inbound'),v('outbound'),v('exit_track'),v('begin'),int(r['smooth'])
 # Check geometry and speed with a separately discretised propagator.
 x,y=L.walk([W.t0],p,h,n=1751)
 gaps.append(L.g.inv(float(u['x']),float(u['y']),x[0],y[0])[-1])
 az=L.g.inv(float(u['x']),float(u['y']),88.80214746716467,-37.75)[0]
 X,Y,H,B=W.location(np.array([0.]),az) if r['i']=='0' else (None,)*4
 if X is not None: assert abs((H[0]/L.rad%360)-p[2])<1e-6
 X,Y=float(u['x']),float(u['y'])
 T,U,V,_=W.met(r['model'][:2],np.array([W.t0]),np.array([X]),np.array([Y]))
 actual=np.hypot(v('outbound')*L.K*np.sin(p[2]*L.rad)-U,v('outbound')*L.K*np.cos(p[2]*L.rad)-V)[0]
 speeds.append(abs(actual-float(u[r['model']+'_480_control'])*(L.K if 'tas' in r['model']else (1.4*287.05287*T[0])**.5)))
 for k in (1,2):
  ok=390<=min(p[:2]) and max(p[:2])<=540 and max(abs(v('first')),abs(v('second')))<=29*k and max(abs(v('freq1')),abs(v('freq2')),abs(v('call')))<=7*k
  assert ok==bool(v('pass'+str(k)))
  if not ok:continue
  keep[r['i'],k,'first'].add((p[-1],r['model']))
  if v('allcall')<=7*k:keep[r['i'],k,'all'].add((p[-1],r['model']))
print('worst fine propagation error',max(gaps),'m, winds',max(speeds),'m/s')
assert max(gaps)<1 and max(speeds)<1.e-5
for k,label in itertools.product((1,2),('first','all')):
 ids=[i for i in pairs if len(keep.get((i,k,label),()))==8]
 assert '0'in ids
 rs=[float(pairs[i]['r'])/1000 for i in ids if i!='0']
 print(k,label,len(rs),min(rs),max(rs),ids[:6])
