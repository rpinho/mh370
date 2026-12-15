import compare as c
import csv
from pathlib import Path
rows=list(csv.DictReader(open('global.csv')))
c.targets={f"b{d['oi_extra_km']}r{d['rank']}":(float(d['lon']),float(d['lat'])) for d in rows if d['oi_extra_km']=='0' and int(d['rank'])<=5}
c.main()
Path('compare.csv').rename('candidates.csv')
