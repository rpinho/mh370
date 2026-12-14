from pathlib import Path
import concurrent.futures as cf,requests,hashlib,json
raw=Path('../raw')
def save(nu):
 n,u=nu;p=raw/n
 if p.exists():return
 try:
  r=requests.get(u,timeout=40)
  print(n,r.status_code,len(r.content),flush=True)
  if r.ok:
   p.write_bytes(r.content)
   (raw/(n+'.json')).write_text(json.dumps(dict(url=u,sha=hashlib.sha256(r.content).hexdigest())))
 except Exception as e:print(n,str(e)[:100],flush=True)
def batch(u):
 with cf.ThreadPoolExecutor(4)as ex:list(ex.map(save,u.items()))
if __name__=='__main__':
 raw.mkdir(exist_ok=True)
 batch({'gsh2':'https://github.com/GenericMappingTools/gshhg-gmt/releases/download/2.3.7/gshhg-shp-2.3.7.zip',
        'part1e.pdf':'https://airflightdisaster.com/wp-content/uploads/2017/01/mh370_ocean_driftv29.pdf'})
 # original2.pdf was previously obtained directly. Reuse the locally archived original.
