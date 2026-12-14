from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests,hashlib,json
base='https://www.marine.csiro.au/~griffin/MH370/fieldwork/'
arc='https://archive.org/wayback/available?url='+base
urls={'field':base,'old':base.replace('https:','http:'),'wp':arc,'cdx':'https://web.archive.org/cdx/search/cdx?url=www.marine.csiro.au/~griffin/MH370/fieldwork/*&output=json&collapse=urlkey','date12':base+'February08/','date11':base+'February07/','date13':base+'February23/','landing':base.removesuffix('fieldwork/')}
for day,d,mm in [(11,'07',2),(12,'08',1),(13,'23',3)]:
 for j in range(1,mm+1):urls[f'd{day}p{j}']=base+f'February{d}/d{day}p{j}map1.mp4'
def one(kv):
 k,u=kv;dest=Path('raw')/k
 j=dest.with_suffix('.json')
 if j.exists():return
 row={'name':k,'requested':u}
 try:
  with requests.get(u,timeout=16,stream=True)as r:
   row.update(status=r.status_code,url=r.url,headers={k:v for k,v in r.headers.items()if k.lower()in ('date','content-type','last-modified','memento-datetime')})
   blob=b''
   for b in r.iter_content(65536):
    blob+=b
    if len(blob)>5000000:raise ValueError('size limit')
   row.update(bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())
   dest.write_bytes(blob)
 except Exception as e:row['error']=str(e)
 print(k,row.get('status'),row.get('bytes'),row.get('url',row.get('error','')),flush=True)
 j.write_text(json.dumps(row,indent=2)+'\n')
def run(urls):
 with ThreadPoolExecutor(5)as p:list(p.map(one,urls.items()))
if __name__=='__main__':run(urls)
