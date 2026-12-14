import requests,csv,concurrent.futures,time,hashlib
from pathlib import Path
def sources():
 for d in ['hycom','ocean','wind']:
  for r in csv.DictReader(open(d+'.csv')):
   yield r['url'].split('?')[0].rsplit('.',1)[0]+'.das'
def one(arg):
 i,url=arg;file=f'../meta/{i:03}.das'
 p=Path(file)
 if not p.exists():
  for _ in range(3):
   try:
    r=requests.get(url,timeout=30)
    if r.ok and r.content.startswith(b'Attributes {'):
     p.write_bytes(r.content);break
   except requests.RequestException:pass
   time.sleep(1)
  else:print('failed',url);return
 return [file,hashlib.sha256(p.read_bytes()).hexdigest(),url]
if __name__=='__main__':
 urls=sorted(set(sources()));print(len(urls))
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  rows=list(pool.map(one,enumerate(urls)))
 if all(rows):
  with open('metadata.csv','w')as f:
   w=csv.writer(f,lineterminator='\n');w.writerow(['file','sha256','url']);w.writerows(rows)
