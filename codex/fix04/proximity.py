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
def build(old,new,sha):
 p,q=[Path(a).read_bytes()for a in (old,new)]
 assert hashlib.sha256(p).hexdigest()=='78f2e5a46f268455e0996a7f7ae70013fde381822e992b2c152ed25fd983a01f'
 rows=lambda v:json.loads(v[6:-1])['data']['ARMADA 86 05']
 assert len(rows(p))==1069 and len(rows(q))==1070
 old=rows(p);new=rows(q)
 changed=[i for i in range(len(old))if old[i][:5]!=new[i][:5]]
 if changed:
  assert hashlib.sha256(q).hexdigest()=='68677c7c54197228fbdf63079bf2cb90ca27380eb1dbb669789cb4c2460d0b62'
  assert changed==[1068] and old[1068][0]==new[1068][0]
  assert [j for j in range(5) if old[1068][j]!=new[1068][j]]==[1,2,4]
  a,b=get(p)[1][-1,:2],get(q)[1][-2,:2]
  print('prior revision metres',round(geo.inv(*a,*b)[2],3))
 edits=[a[0] for a,b in zip(rows(p),rows(q))if a!=b]
 print('marker edits',edits)
 Path('edits.txt').write_text(json.dumps(edits)+'\n')
 times,xy=get(q);assert times[1068]==dt.datetime.fromisoformat('2026-12-14T03:30:00+00:00').timestamp()
 keep=times>=dt.datetime.fromisoformat('2026-12-06T00:00:00+00:00').timestamp()
 np.savez_compressed('fixes.npz',times=times[keep],xy=xy[keep,:2]);Path('source.txt').write_text(sha+' '+hashlib.sha256(q).hexdigest()+'\n')
def run():
 a=np.load('fixes.npz');p=a['xy'];t=a['times'];assert np.all(np.diff(t)==1800) and len(p)==393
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
 trials()
 if len(sys.argv)>1:build(*sys.argv[1:])
 run()
