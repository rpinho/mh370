from pathlib import Path
import csv,hashlib,sys
def check(r,data):
 return len(data)==int(r['bytes']) and hashlib.sha256(data).hexdigest()==r['sha256']
for r in csv.DictReader(open('sources.csv')):
 p=Path('../raw')/r['file']
 if not p.exists() and '--fetch' in sys.argv:
  import requests
  assert r['url'].startswith('https://www.mot.gov.my/')
  response=requests.get(r['url'],timeout=120)
  response.raise_for_status()
  if not check(r,response.content):
   if p.suffix=='.html':
    print('Live portal snapshot changed, retain original snapshot for replay',p)
    continue
   raise ValueError('Original PDF changed: '+str(p))
  p.write_bytes(response.content)
 assert check(r,p.read_bytes()),p
print('Fingerprints verified')
