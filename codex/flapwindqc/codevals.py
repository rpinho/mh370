import numpy as np,eccodes as e
from pathlib import Path
d=np.load('valid_508.npz')
for k in 'uv':
 z=d[k+'6']+.1*d[k+'6_ncar_minus_psl_tenths']
 fields={t:g for t,g in zip(d['utc6'],z)}
 n=0;maxerr=0.
 for p in sorted(Path('../raw').glob(k.upper()+'GRDhag.10.????')):
  if not p.name[-4:].isdigit():continue
  with open(p,'rb')as f:
   while True:
    g=e.codes_grib_new_from_file(f)
    if g is None:break
    date=str(e.codes_get(g,'validityDate'));h=e.codes_get(g,'validityTime')//100
    key=np.datetime64(date[:4]+'-'+date[4:6]+'-'+date[6:8]+f'T{h:02d}')
    if key in fields:
     if n==0:
      lat=e.codes_get_array(g,'latitudes').reshape(94,192)[:,0]
      lon=e.codes_get_array(g,'longitudes').reshape(94,192)[0]
      y=np.argmin(abs(lat[:,None]-d['lat'][None,:]),axis=0)
      x=np.argmin(abs(lon[:,None]-d['lon'][None,:]),axis=0)
      assert np.max(abs(lat[y]-d['lat']))<.001 and np.max(abs(lon[x]-d['lon']))<.001
     v=e.codes_get_values(g).reshape(94,192)
     maxerr=max(maxerr,np.max(abs(v[y[:,None],x]-fields[key])))
     n+=1
    e.codes_release(g)
 assert n==2035 and maxerr<2e-6
 print(k,n,maxerr)
