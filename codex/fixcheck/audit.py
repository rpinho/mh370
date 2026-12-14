from checks import *
import sys
def endpoint(old,new):
 raw=Path(new).read_bytes()
 assert hashlib.sha256(raw).hexdigest()=='f94c3c8172827f174a6d1e7065611f1d7f6b942e6d6f6e367b6ff49962ed4e40'
 t,z=get(Path(old).read_bytes());u,y=get(raw)
 assert len(t)==1044 and len(u)==1045 and np.array_equal(u[:-1],t) and np.array_equal(y[:-1],z,equal_nan=True)
 v,d=step(y[:-1,:2],y[1:,:2],'nm')
 # No full raw track in the deliverable.
 with open('endpoints.csv','w')as f:
  w=csv.writer(f);w.writerow('ending_utc reported_kt reported_deg displacement_kt predicted_deg'.split())
  for ts in ['2026-12-10T22:00:00+00:00','2026-12-13T15:00:00+00:00','2026-12-13T15:30:00+00:00']:
   i,=np.flatnonzero(u==dt.datetime.fromisoformat(ts).timestamp())
   w.writerow([ts,*y[i,2:],round(v[i-1],8),round(d[i-1],8)])
def audit():
 z=np.load('motions.npz');test=z['hold']
 v,d=z['obs'][test].T;x,y=z['nm_ending'][test].T
 good=np.isfinite(v)&np.isfinite(d)&(v>=1)
 assert np.isfinite(v).all() and len(v)==174 and good.sum()==40
 def matches(i,j):
  return int(np.count_nonzero(abs(v-x[i])<=.05)),int(np.count_nonzero(good&(abs(angles(d-y[j]))<=.5)&(abs(v-x[i])<=.05)))
 idx=np.arange(len(v))
 assert matches(idx,idx)==(174,40)
 rng=np.random.default_rng(65762)
 pools=[]
 for _ in range(4096):
  p=rng.permutation(idx);pools.append([*matches(p,p),matches(idx,rng.permutation(idx))[1]])
 shifted=[matches(np.roll(idx,i),np.roll(idx,i))for i in idx[1:]]
 for name,arr in [('permuted',pools),('rotated',shifted)]:
  print(name,len(arr),'median and max',np.median(arr,axis=0),np.max(arr,axis=0))
  assert np.max(arr,axis=0)[0]<174 and np.max(arr,axis=0)[1]<40
 assert max(row[2] for row in pools)<40
 valid=~test&np.isfinite(z['obs'][:,0])
 err=abs(z['nm_ending'][:,0]-z['obs'][:,0])[valid]
 assert len(err)==867 and sum(err>.05)==2 and max(err)<.0504
 rows=list(csv.DictReader(open('endpoints.csv')))
 assert len(rows)==3 and [float(r['reported_kt'])for r in rows]==[.4,3.2,1.9]
 for r in rows:
  assert abs(float(r['reported_kt'])-float(r['displacement_kt']))<.05
 assert np.isnan(float(rows[-1]['reported_deg']))
 for r in list(csv.DictReader(open('detours.csv')))[:2]:
  for k,s in zip(['launch','pickup'],rows):
   required=float(r[k+'_path_km'])/.926
   assert required>float(s['reported_kt'])+.05
   print(k,'if path average (kt)',round(required,3),'display',s['reported_kt'])
if __name__=='__main__':
 if len(sys.argv)>1:endpoint(*sys.argv[1:])
 audit()
