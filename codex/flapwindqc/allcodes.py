from pathlib import Path
import datetime as dt,calendar
import eccodes as e
from collections import Counter
import numpy as np
clock=dt.datetime(2014,3,1)
reports=[]
for k in 'UV':
 c=Counter()
 expected=clock
 for f in sorted(Path('../raw').glob(k+'GRDhag.10.????')):
  if not f.name[-4:].isdigit():continue
  with open(f,'rb')as h:
   while True:
    z=e.codes_grib_new_from_file(h)
    if z is None:break
    def get(a):return e.codes_get(z,a)
    assert get('shortName')=='10'+k.lower()
    ref=dt.datetime.strptime(f"{get('dataDate')} {get('dataTime'):04d}",'%Y%m%d %H%M')
    valid=dt.datetime.strptime(f"{get('validityDate')} {get('validityTime'):04d}",'%Y%m%d %H%M')
    c[(get('centre'),get('generatingProcessIdentifier'),get('gridType'),get('stepRange'),get('timeRangeIndicator'),get('units'),get('indicatorOfUnitOfTimeRange'))]+=1
    assert ref==expected
    expected+=dt.timedelta(hours=6)
    assert valid==expected
    e.codes_release(z)
 assert sum(c.values())==2072 and expected==dt.datetime(2015,8,1)
 for key,n in c.items():reports.append(f'{k}: {key} {n}')
Path('allcodes.txt').write_text('\n'.join(reports)+'\n')
print('\n'.join(reports))
