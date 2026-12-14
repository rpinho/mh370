from pathlib import Path
import json,hashlib,csv,requests
from bs4 import BeautifulSoup
import pymupdf,sys
raw=Path('../raw')
def pget(k,n):return ' '.join(pymupdf.open(raw/k)[n-1].get_text().split())
for r in csv.DictReader(open('manifest.csv')):
 p=raw/r['name']
 if '--fetch' in sys.argv and not p.exists():
  res=requests.get(r['url'],timeout=60);res.raise_for_status()
  if hashlib.sha256(res.content).hexdigest()!=r['sha256']:print('Changed, use frozen snapshot',p);continue
  p.write_bytes(res.content)
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256'],p
def j(k):return json.loads((raw/(k+'.json')).read_bytes())
assert j('q1')['totalResults']=='1' and j('q1')['dataCollections'][0]['dataCollectionId']==22476
assert j('dap')['dataEndDate']=='2016-06-30' and j('dap')['fileCount']==0 and j('dap')['description'].startswith('Modelled trajectories')
assert not j('files')['file'] and not j('support')['supportingFiles']
for k in ['q2','query','qsea','qtrial']:assert j(k)['totalResults']=='0' and j(k)['complete']
assert j('doi')['meta']['total']==1 and j('doi')['data'][0]['id'].endswith('a03-2016.2032')
assert all(not x['archived_snapshots'] for x in [json.loads(t.read_bytes())for p in ['avail*.json','film*.json']for t in raw.glob(p)])
assert 'd12p2map1.mp4'in j('anim')['url']
d=pymupdf.open(raw/'rep2.pdf')
assert d.embfile_count()==0 and len(d)==26
assert 'd12p2map1.mp4'in d[14].get_links()[0]['uri']
assert '2, 2 and 3'in pget('rep2.pdf',13)
assert '16°'in pget('rep2.pdf',16)
assert '3.1 kg'in pget('dga.pdf',15)and'13.5 kg'in pget('dga.pdf',16)
assert '37 kg'in pget('dga.pdf',58)
assert round(.153*.02*1025,1)==3.1
print('Registry and document anchors checked.')
