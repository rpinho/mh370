from acquire import *
import hashlib,csv,sys
rows=list(csv.DictReader(open('manifest.csv')))
if '--fetch'in sys.argv:
 Path('raw').mkdir(exist_ok=True)
 def get(r):
  path=Path('raw')/r['name']
  if path.exists():return
  response=requests.get(r['url'],timeout=150)
  b=response.content
  if hashlib.sha256(b).hexdigest()==r['sha256']:path.write_bytes(b)
  else:print('Changed or unreachable',r['name'],response.status_code)
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(get,rows))
for r in rows:
 path=Path('raw')/r['name']
 assert path.stat().st_size==int(r['bytes'])
 assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256'],str(path)
print('SHA256 verified',len(rows),'inputs')
