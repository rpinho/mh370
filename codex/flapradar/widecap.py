import requests,hashlib,pathlib,json,concurrent.futures as cf
p=pathlib.Path('../raw')
def one(x):
 u=next(l['href'] for l in x['links'] if l['href'].endswith('.cap') and l['href'].startswith('https:'))
 assert u.startswith('https://archive.podaac.earthdata.nasa.gov/podaac-ops-cumulus-protected/AQUARIUS_L2_SSS_CAP_V5/Q')
 f=p/u.split('/')[-1]
 if f.exists():return
 r=requests.get(u,headers={'Authorization':'Bearer '+(pathlib.Path.home()/'.config/earthdata/token').read_text().strip()},timeout=90)
 print(f.name, r.status_code,len(r.content),flush=True)
 if r.ok and r.content.startswith(b'\x89HDF'): f.write_bytes(r.content)
with cf.ThreadPoolExecutor(3) as ex:list(ex.map(one,json.load(open(p/'capmore'))['feed']['entry']))
