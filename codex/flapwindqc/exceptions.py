import numpy as np,csv
from pathlib import Path
a=np.load('valid_508.npz')
frames=list(csv.DictReader(open('frames.csv')))
errcols=['max_grib_nc_ms','rms_grib_psl','max_local_version_ms']
lines=[]
for var in ('U','V'):
 subset=[row for row in frames if row['source'].startswith(var)]
 diff=[row for row in subset if float(row['max_grib_nc_ms'])>.05]
 times=np.array([row['ref']for row in diff],dtype='datetime64[h]')
 spans=np.split(times,np.flatnonzero(np.diff(times)!=np.timedelta64(6,'h'))+1)
 lines.append(f'{var} differences {len(times)}/{len(subset)}, reference labels')
 for dates in spans:
  lines.append(f'  {dates[0]} through {dates[-1]} inclusive count {len(dates)}')
 assert len(times)==114
 if var=='U':u=times
 else:assert np.array_equal(u,times)
d=np.hypot(a['u6_ncar_minus_psl_tenths']*.1,a['v6_ncar_minus_psl_tenths']*.1)
select=np.isin(a['utc6']-np.timedelta64(6,'h'),u)
assert np.array_equal(select,d.max((1,2))>0)
for name,y in [('all',np.ones(len(a['lat']),bool)),('south',a['lat']<=-30)]:
 for tag,x in [('all',d[:,y]),('differing',d[select][:,y])]:
  lines.append(f'{name}, {tag}: changed vectors {(x>0).sum()} / {x.size}. vector RMS {np.mean(x**2)**.5:.5f}, P99 {np.percentile(x,99):.5f}, max {x.max():.5f} m/s')
Path('exceptions.txt').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
