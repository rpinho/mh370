from pathlib import Path
exec(Path('vector.py').read_text().split('def one(job):')[0])
G=Geod(ellps='WGS84')
prev={(r['grid'],int(r['seed']),r['site'],r['rule']):r for r in rows('vectors.csv')if r['policy']=='nearest'}
def labels(phi,rot):return (np.floor((phi+22.5-rot)/45).astype(int)%8)
angles=rng.uniform(-180,180,8192);x0=np.full_like(angles,55.53);y0=np.full_like(angles,-21.12)
x1,y1,_=G.fwd(x0,y0,angles,rng.uniform(100,45000,len(angles)))
back=G.inv(x0,y0,x1,y1)[0]
assert abs(angles-back).max()<1e-8
assert np.array_equal(labels(back,0),labels(angles,0))
assert np.array_equal((labels(back,0)+2)%8,labels(angles+90,0))
def one(job):
 label,seed=job;field=sets[label];n=2048
 rng=np.random.default_rng(seed+7)
 angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
 result=[]
 for site,(x,y)in list(origins().items())[:2]:
  xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
  for k,rule in enumerate(rules):
   r,v=run(field,winds['v6'],seed,xy,policy=2,kind=k)
   row=prev[label,seed,site,rule]
   assert hashlib.sha256(v.tobytes()).hexdigest()==row['sha256']
   first=v[:,1]==1;t=v[first,0];lon,lat=v[first,2],v[first,3]
   assert len(t)==int(row['first']) and (t>418).sum()==int(row['late'])
   if not len(t):continue
   phi,_,d=G.inv(np.full_like(lon,55.53),np.full_like(lat,-21.12),lon,lat)
   assert (d<65000).all() and (d>10000).all()
   result.extend([[label,seed,site,rule,j,th,dd,p]for j,th,dd,p in zip(np.flatnonzero(first),t,d,phi)])
 print(label,seed,flush=True)
 return result
with ThreadPoolExecutor(6)as ex:table=[r for block in ex.map(one,[(name,seed)for seed in range(115001,115017)for name in sets])for r in block]
save('sectors','grid seed site rule particle days distance_m bearing_deg',table)
out=[]
for name in sets:
 for tag in rules:
  for window in [508,90,30]:
   for rot in [0,11.25,-11.25]:
    for site in ['A','SE']:
     phi=np.array([r[-1] for r in table if r[0]==name and r[2:4]==[site,tag]and r[5]>508-window])
     cts=np.bincount(labels(phi,rot),minlength=8)
     out.append([name,tag,window,rot,site,len(phi),*cts,sum(cts[:2])])
save('sectorcount','grid rule window rotation site first N NE E SE S SW W NW north_pair',out)
