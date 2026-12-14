from pathlib import Path
import json,hashlib,subprocess,concurrent.futures
d=Path('../raw')
records=json.loads((d/'record.json').read_text())['files']
def get(r):
 name=r['key']
 assert Path(name).name==name and name.endswith(('.pdf','.png','.md','.csv'))
 p=d/name
 if not p.exists():subprocess.run(['curl','-fsSL','--retry','2','--max-time','90','https://zenodo.org/records/20263776/files/'+name+'?download=1','-o',str(p)],check=True)
 assert len(p.read_bytes())==r['size']and 'md5:'+hashlib.md5(p.read_bytes()).hexdigest()==r['checksum']
 print(name,flush=True)
with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(get,records))

import pymupdf
for p in d.glob('*.pdf'):
 with pymupdf.open(p)as doc:p.with_suffix('.txt').write_text('\n'.join(page.get_text()for page in doc))
