from checks import *
import sys
def coords():
 a={r['site']:(float(r['lon']),float(r['lat']))for r in csv.DictReader(open('sites.csv'))if r['site'] in ['A','B','C','FE0194','FE0196']}
 a.update({r['id']:(float(r['lon']),float(r['lat']))for r in csv.DictReader(open('samples.csv'))if r['old_keep']=='1'})
 assert len(a)==22
 for f,k,tag in [('centres','lat','arc'),('edges','group','gap'),('contacts','id','')]:
  for r in csv.DictReader(open(f+'.csv')):
   if r.get('window','core')=='core':a[tag+r[k]]=(float(r['lon']),float(r['lat']))
 assert len(a)==53
 return a
def bound(p,q): return np.maximum(0.,(p+q-25)*.5)
def trials():
 lab();rng=np.random.default_rng(3715);n=4096
 x,y=rng.uniform([85,-40],[100,-25],(n,2)).T
 az=rng.uniform(-180,180,n);dist=rng.uniform(.01,24.8,n);frac=rng.random(n)
 p=geo.fwd(x,y,az,dist*frac*1000)[:2];q=geo.fwd(x,y,az+180,dist*(1-frac)*1000)[:2]
 a=geo.inv(*p,x,y)[2]/1000;b=geo.inv(*q,x,y)[2]/1000
 assert (bound(a,b)==0).all()
 miss=geo.fwd(x,y,az+90,np.full(n,50000.))[:2]
 assert (bound(geo.inv(*p,*miss)[2]/1000,geo.inv(*q,*miss)[2]/1000)>25).all()
 idx=rng.permutation(n);bad=geo.inv(*p,q[0][idx],q[1][idx])[2]/1000
 assert (bad<=25).sum()<20
 fake=[['2026-12-13T00:00:00Z',0,0,0,0],['2026-12-13T00:30:00Z',0,0,0,0]]
 for case in (fake[::-1],fake*2,[fake[0]]*2):
  try:get(('parse('+json.dumps({'data':{'ARMADA 86 05':case}})+')').encode())
  except AssertionError:continue
  raise ValueError('bad time accepted')
 print('injections, far, scrambled pass',n,n,(bad<=25).sum())
def compare_previous(old,new):
 assert len(new)==len(old)+1 and len(old)>1
 assert all(a[:5]==b[:5]for a,b in zip(old[:-1],new))
 # Record corrections to the immediately preceding report only. Earlier
 # revisions require manual re-audit. Preserve timestamp and provenance.
 a,b=old[-1],new[-2]
 assert a[0]==b[0]
 if a[:5]!=b[:5]:
  assert len(a)>=5 and len(b)>=5
  delta=geo.inv(a[2],a[1],b[2],b[1])[2]
  assert np.isfinite(delta) and 0<=delta<=2000
  return round(delta,3)
 return 0.
def regression():
 a=['2026-12-14 03:00Z',-35.,92.,76,9]
 b=['2026-12-14 03:30Z',-35.,92.05,76,9]
 c=['2026-12-14 04:00Z',-35.,92.1,76,9]
 edit=b[:];edit[1]+=.001
 assert 100<compare_previous([a,b],[a,edit,c])<120
 assert compare_previous([a,b],[a,b,c])==0
 for bad in ([a,c,c],[b,b,c],[a,[b[0],-34,92,76,9],c]):
  try:compare_previous([a,b],bad)
  except AssertionError:continue
  raise AssertionError('Uncaught edit')
def build(old,new,sha):
 p,q=[Path(a).read_bytes()for a in (old,new)]
 assert hashlib.sha256(p).hexdigest()=='68677c7c54197228fbdf63079bf2cb90ca27380eb1dbb669789cb4c2460d0b62'
 rows=lambda v:json.loads(v[6:-1])['data']['ARMADA 86 05']
 assert len(rows(p))==1070 and len(rows(q))==1071
 old=rows(p);new=rows(q)
 print('revision metres',compare_previous(old,new))
 edits=[a[0] for a,b in zip(rows(p),rows(q))if a!=b]
 print('marker edits',edits)
 Path('edits.txt').write_text(json.dumps(edits)+'\n')
 times,xy=get(q);assert times[1069]==dt.datetime.fromisoformat('2026-12-14T04:00:00+00:00').timestamp()
 keep=times>=dt.datetime.fromisoformat('2026-12-06T00:00:00+00:00').timestamp()
 np.savez_compressed('fixes.npz',times=times[keep],xy=xy[keep,:2]);Path('source.txt').write_text(sha+' '+hashlib.sha256(q).hexdigest()+'\n')
def run():
 a=np.load('fixes.npz');p=a['xy'];t=a['times'];assert np.all(np.diff(t)==1800) and len(p)==394
 speed=step(p[:-1],p[1:],'ellipsoid')[0]*1.852;assert speed.max()<50
 print('fixes, maximum implied km/h',len(p),speed.max(),dt.datetime.fromtimestamp(t[-1],dt.timezone.utc))
 results=[]
 for k,xy in coords().items():
  q=np.broadcast_to(xy,p.shape).copy()
  d=geo.inv(*p.T,*q.T)[2]/1000
  sphere=step(p,q,'sphere',1)[0]*1.852
  assert np.max(np.abs(d-sphere)/d)<.006
  lower=bound(d[:-1],d[1:]);assert lower.min()<=d.min()+1e-6
  results.append([k,d[:-1].min(),d.min(),lower.min(),sphere.min(),d[-1],dt.datetime.fromtimestamp(t[d.argmin()],dt.timezone.utc).isoformat()])
 with open('bounds.csv','w')as f:
  w=csv.writer(f);w.writerow('site previous_min_km nearest_km floor_km sphere_km latest_km nearest_utc'.split())
  for r in results:w.writerow([r[0],*np.round(r[1:-1],5),r[-1]])
 m=np.array([r[1:6]for r in results]);print('improved',np.sum(m[:,1]<m[:,0]))
 for lo,hi in [(0,22),(22,48),(48,53)]:
  _,actual,floor,sph,_=m[lo:hi].T
  print(lo,hi,'minimum sampled and bound',min(actual),min(floor))
  for radius in (1,5,10,25):print(radius,(actual<=radius).sum(),((actual>radius)&(floor<=radius)).sum(),(floor>radius).sum(),'sphere disagrees',np.sum((actual<=radius)!=(sph<=radius)))
if __name__=='__main__':
 regression()
 trials()
 if len(sys.argv)>1:build(*sys.argv[1:])
 run()
