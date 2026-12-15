"""Package further cached controls independently of main manifest."""
import json,math,hashlib,shutil
from pathlib import Path
d=Path('analysis/data')
orig=json.loads((d/'manifest.json').read_text())
extra={}
contacts=Path('../contacts')
for f in json.load(open(contacts/'p2.geojson'))['features']:
 p=f['properties'];n=p['CONTACT_RE'].split('_')[0]
 if n=='FE0086' or 'bright' not in p['CONTACT_DE'].lower():continue
 tag='Web_'+n
 if tag in orig:extra[tag]=orig[tag];continue
 x,y=f['geometry']['coordinates']
 t=32768;col=(x+180)/360*t;row=(1-math.asinh(math.tan(math.radians(y)))/math.pi)/2*t
 file=tag+'.png'
 shutil.copy(contacts/'tiles'/f'{n}_15.png',d/file)
 extra[tag]=dict(meta={k:p[k] for k in ('CONTACT_RE','CONTACT_DE','HEADING_D')},lon=x,lat=y,col=int(col),row=int(row),file=file,sha=hashlib.sha256((d/file).read_bytes()).hexdigest(),url=f'https://mh370-tiles.ausseabed.gov.au/MH370_Phase2_5m_WGS84/L15R{int(row)}C{int(col)}.png')
(d/'bright.json').write_text(json.dumps(extra,indent=2))
shutil.copy(contacts/'img/FE0152_sidescan.jpg',d)
