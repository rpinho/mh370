from pathlib import Path
import subprocess,hashlib,json
from concurrent.futures import ThreadPoolExecutor
ROOT=Path('raw')
items={
'timeline.html':'https://www.amsa.gov.au/safety-navigation/search-and-rescue/search-malaysia-airlines-flight-mh370',
'operational.pdf':'https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf',
'drift1.pdf':'https://www.atsb.gov.au/sites/default/files/2024-02/mh370_ocean_driftv29.pdf',
'drift2.pdf':'https://www.atsb.gov.au/sites/default/files/media/5772655/mh370_ocean_driftii_final.pdf',
'reports.html':'https://www.atsb.gov.au/mh370-operational-search-reports'}
def get(arg):
 f,url=arg;p=ROOT/f
 if not p.exists():subprocess.run(['curl','-q','-fsSL','--max-time','80','--retry','1',url,'-o',str(p)],check=True)
 print(f,p.stat().st_size,flush=True)
 return f,dict(url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__':
 with ThreadPoolExecutor(4)as pool:out=dict(pool.map(get,items.items()))
 Path('sources.json').write_text(json.dumps(out,indent=2)+'\n')
