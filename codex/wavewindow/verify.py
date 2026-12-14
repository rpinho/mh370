import numpy as np, csv
src=list(csv.DictReader(open('sources.csv')))
assert len(src)==len(set(r['file'] for r in src))==130
assert sum(int(r['bytes']) for r in src)>59000000
win=list(csv.DictReader(open('windows.csv')))
assert [w['model'] for w in win]==['noaa','noaa','ecmwf','ecmwf']
assert all(float(w['detour_min'])>4 and float(w['detour_max'])<5 for w in win[::2])
assert all(float(w['detour_min'])>2 and float(w['detour_max'])<3 for w in win[1::2])
rows=list(csv.DictReader(open('track.csv')))
assert len(rows)==369 and rows[-1]['utc']=='2026-12-13T16:00'
assert np.allclose(np.load('positions.npy'),np.array([[float(r[k])for k in ('lon','lat')]for r in rows]),rtol=0,atol=1.e-9)
for key in ['noaa_hs','ecmwf_hs']:
 a=np.array([float(r[key])for r in rows])
 assert sum(a<=a[235])==348
 b=[max(a[j],a[j+130])for j in range(len(a)-130)]
 assert len(b)==239 and sum(v<=b[235] for v in b)==197
print('verified both models',sum(int(r['bytes'])for r in src),'source bytes')
