from run import *
# Secondary pass using raw dates, spherical metric, no QC prerequisite.
seen=[];overlap=[];suspect=[];positions=0
for r in csv.DictReader(open('inventory.csv')):
 p=Path('../raw')/Path(r['path']).name
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
 with Dataset(p)as f:
  t=f['JULD'][:];x,y=np.deg2rad(f['LONGITUDE'][:]),np.deg2rad(f['LATITUDE'][:])
  valid=np.flatnonzero(((t>=ta)&(t<tb)&(abs(x)<=np.pi)&(abs(y)<np.pi/2)).filled(False))
  if not len(valid):continue
  positions+=len(valid)
  km=np.full(len(valid),np.inf)
  for cx,cy in np.deg2rad(centers):
   h=np.sin((y[valid]-cy)/2)**2+np.cos(cy)*np.cos(y[valid])*np.sin((x[valid]-cx)/2)**2
   km=np.minimum(km,12742*np.arcsin(np.sqrt(h)))
  for i in valid[km<100]:
   seen.append((p.name,int(i)))
  # Broaden time and place to catch episodes that bracket the window.
  if np.any((km<125)&(t[valid]>=z1-1)&(t[valid]<=z2+1)):overlap.append(p.name)
print('raw times',positions,len(seen),'window extended 24h each side, radius 125km',overlap)
assert not overlap
assert set(seen)=={(r['file'],int(r['i'])) for r in csv.DictReader(open('hits.csv')) if r['within']=='1'}
