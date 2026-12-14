import eccodes as e,datetime as dt
from pathlib import Path
lines=[]
for k in ('U','V'):
 with open('../raw/'+k+'GRDhag.10.1405','rb')as f:
  for i in range(124):
   g=e.codes_grib_new_from_file(f)
   assert e.codes_get(g,'shortName')=='10'+k.lower() and e.codes_get(g,'typeOfLevel')=='heightAboveGround'
   assert e.codes_get(g,'stepRange')=='6'
   for key,n in [('data',i),('validity',i+1)]:
    stamp=dt.datetime(2014,5,1)+dt.timedelta(hours=6*n)
    assert e.codes_get(g,key+'Date')==int(stamp.strftime('%Y%m%d'))
    assert e.codes_get(g,key+'Time')==int(stamp.strftime('%H%M'))
   e.codes_release(g)
  assert e.codes_grib_new_from_file(f)is None
  lines.append(f'ecCodes {e.__version__} verified {i+1} {k} 10 m records. First ref 20140501 0000, last valid {stamp} UTC. Every validity time equals data time + 6 hours.')
Path('official.txt').write_text('\n'.join(lines)+'\n')
