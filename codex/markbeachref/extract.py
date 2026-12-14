"""Independent reconstruction of the source proxy, plus actual GDP end codes."""
import os, json, hashlib, datetime, csv
from pathlib import Path
import numpy as np
import netCDF4
from scipy.ndimage import maximum_filter

def check(f,h):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h, f
    return f

def zones(y,x):
    return np.select([(y>=-36)&(y<=-14)&(x>=112.5)&(x<=125.25),
                      (y>=-36)&(y<=5)&(x>=18)&(x<=65)],[1,2],0)

def region_mask(y,x):
    with netCDF4.Dataset(check(base/'gdp_monthlymeans.nc','455030cd7a460c97c61c0c8d38f66b99cf76bfe95235359462c7a62310414c3a')) as ds:
        u = ds['U'][0].T.filled(np.nan)
        gy,gx = ds['latitude'][:].data,ds['longitude'][:].data
    holes=(~np.isfinite(u))|(np.abs(u)>10)
    near=maximum_filter(holes,size=5)
    yy,xx=np.meshgrid(gy,gx,indexing='ij')
    region=zones(yy,xx)*near
    for south,north,west,east in [(-21.65,-20.6,54.95,56.1),(-20.8,-19.7,57,58.15),(-20.2,-19.2,62.9,63.95)]:
        region[(yy>=south)&(yy<=north)&(xx>=west)&(xx<=east)]=2
    return region[np.rint((y-gy[0])*4).astype(int),np.rint((x-gx[0])*4).astype(int)]

base=Path(os.getenv('GDP_DATA','<local>/agy_swarm_1213/mh370_drift_bayesian/data'))
s=json.loads(check(Path('wa_beach_unblind.json'),'560659302c172793fbf9b771f7fbd6eceb30255e392e8fa57c906244e77656bd').read_text())['model_a_gdp']
d=np.load(check(base/'gdp_tracks_io_2005_2024.npz','a1448fd6306db1e9eb65aef889d2a1259f297cee8dfd89c6390f0e9c449e79d2'))
uid,t,y,x,und=[d[k] for k in ('drifter_id','time_sec','lat','lon','undrogued')]
y,x=y.astype(float),x.astype(float)
assert len(t)==1112359 and x.max()==120
assert np.all((uid[1:]>uid[:-1])|((uid[1:]==uid[:-1])&(t[1:]>t[:-1])))
proxy=region_mask(y,x)
ids={}
for row in list(csv.reader(check(Path('ends.csv'),'4bcad6f4e376b509efcae01e7ea75b9384c90e279d973227a2d267e15682f925').open()))[1:]:
    h=int(hashlib.blake2b(row[0].encode(),digest_size=8).hexdigest(),16)
    assert h not in ids
    ids[h]=row
records=[]
events=[]
radii={100:[],150:[],200:[]}
for lat in s['lats']:
    theta,ss,la=np.radians([45.55,1.64,lat])
    lon=64.51+np.degrees(np.arccos((np.cos(theta)-np.sin(la)*np.sin(ss))/(np.cos(la)*np.cos(ss))))
    idx=np.flatnonzero((abs(y-lat)<=2)&(abs(x-lon)<=3))
    for u,p,n in zip(*np.unique(uid[idx],return_index=True,return_counts=True)):
        did,ed,ey,ex,code=ids[int(u)]
        assert bool(ed) or int(code)==0
        tt=datetime.datetime.fromisoformat(ed).timestamp() if ed else None
        i=idx[p]
        dt=(tt-t[i])/86400 if tt else None
        z=int(zones(float(ey),float(ex))) if ed else 0
        grounded=z if int(code)==1 and 0<dt<=1095 else 0
        j=np.searchsorted(uid,u,side='right')
        hits=np.flatnonzero((proxy[i+1:j]>0) & (t[i+1:j]<=t[i]+86400*1095))
        found=int(proxy[i+1+hits[0]]) if len(hits) else 0
        entered=datetime.datetime.fromtimestamp(int(t[i]),datetime.timezone.utc)
        obs=int((t[j-1]-t[i])/86400)
        dist=np.hypot(y[idx[p:p+n]]-lat,(x[idx[p:p+n]]-lon)*np.cos(la))
        at=idx[p:p+n]
        day0=1394236800
        mar=np.flatnonzero(abs(t[at]-day0)<=86400*45)
        if mar.size:
            ab=at[mar]
            events.append(dict(id=did,south=int(-lat),min_km=round(111.2*dist[mar].min(),3),
                    und_days=int(und[ab].sum()),days=len(ab),code=code))
        for rad,rows in radii.items():
            first=np.flatnonzero(111.2*dist<=rad)
            if len(first):
                a=at[first[0]]
                lag=(tt-t[a])/86400 if tt else None
                gt=z if int(code)==1 and 0<lag<=1095 else 0
                rows.append(dict(id=did,south=int(-lat),date=datetime.datetime.fromtimestamp(int(t[a]),datetime.timezone.utc).date().isoformat(),und=int(und[a]),entry_km=round(111.2*dist[first[0]],3),grounded=gt,code=code,end_days=lag if lag is not None else '',observed_span_days=int((t[j-1]-t[a])/86400)))
        records.append(dict(id=did,south=int(-lat),date=entered.date().isoformat(),und=int(und[i]),
                   distance_km=round(111.2*dist.min(),3),proxy=found,grounded=grounded,code=code,
                   end_days=dt if dt is not None else '',observed_span_days=obs))
for name,c in [('n_pass',None),('n_wa',1),('n_wio',2)]:
    m=[sum(r['south']==-lat and (c is None or r['proxy']==c) for r in records) for lat in s['lats']]
    print(name,m)
    assert m==s[name]
with open('entries.csv','w') as f:
    w=csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
    w.writeheader()
    w.writerows(records)

for name,rows in [('event',events)]+list(radii.items()):
    if type(name)==int:
        best={}
        for row in sorted(rows,key=lambda r:(r['date'],r['entry_km'],r['south'])):
            best.setdefault(row['id'],row)
        rows=list(best.values())
    with open(f'{name}.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
