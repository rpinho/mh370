from prepare import *
import hashlib,json
p=Path('../raw')
manifest={}
for f in sorted(p.glob('*.record')):
 r=json.loads(f.read_text());k=f.stem
 if r.get('code'):
  assert hashlib.sha256((p/k).read_bytes()).hexdigest()==r['sha']
 manifest[k]=r
for k in ('wide','capmore'):
 valid=json.loads((p/k).read_text())['feed']['entry']
 for x in valid:
  u,=[l['href'] for l in x['links'] if l['href'].startswith('https://archive.podaac.earthdata.nasa.gov/podaac-ops-cumulus-protected/AQUARIUS_L2_SSS') and l['href'].endswith(('.0','.cap'))]
  f=p/u.split('/')[-1]
  manifest[f.name]=dict(url=u,sha=hashlib.sha256(f.read_bytes()).hexdigest(),size=f.stat().st_size)
assert len(manifest)==len([f for f in p.iterdir() if f.suffix=='.record' or f.name.startswith('Q')])
Path('receipts.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
