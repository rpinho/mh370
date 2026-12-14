import requests,concurrent.futures as cf,json,hashlib,time
from pathlib import Path
raw=Path('raw')
def one(q):
 k,u=q;fp=raw/(k+'.status')
 if fp.exists():return
 status={'url':u}
 try:
  with requests.get(u,timeout=20,stream=True)as r:
   status.update(code=r.status_code,final=r.url,mime=r.headers.get('Content-Type'),size=r.headers.get('Content-Length'))
   if int(status['size']or '0')>8000000:status['skip']='over 8 MB'
   else:
    b=bytearray()
    for chunk in r.iter_content(64000):
     b.extend(chunk)
     if len(b)>8000000:status['skip']='truncated metadata request';break
    (raw/k).write_bytes(b)
    status.update(sha256=hashlib.sha256(b).hexdigest(),n=len(b))
 except Exception as e:status.update(error=str(e)[:220])
 fp.write_text(json.dumps(status))
 print(k,status.get('code'),status.get('n'),status.get('error','')[:130],flush=True)
def batch(a):
 with cf.ThreadPoolExecutor(6)as e:list(e.map(one,a.items()))
if __name__=='__main__':
 batch(dict(ga='https://www.ga.gov.au/scientific-topics/marine-and-coastal/showcase/mh370-data-release',ands='https://researchdata.edu.au/the-search-flight-images-visualisation/3436437',dc='https://api.datacite.org/dois?query=MH370&page%5Bsize%5D=100',ec='https://ecat.ga.gov.au/geonetwork/srv/eng/q?any=MH370&from=1&to=100',aws='https://ausseabed-public-warehouse.s3.ap-southeast-2.amazonaws.com/?list-type=2&delimiter=/',catalog='https://ecat.ga.gov.au/geonetwork/srv/api/records?any=MH370',asb='https://www.ausseabed.gov.au/data',openaire='https://api.openaire.eu/search/datasets?keywords=MH370&format=json',data='https://data.gov.au/data/api/3/action/package_search?q=MH370&rows=100',aodn='https://catalogue.aodn.org.au/geonetwork/srv/eng/q?any=MH370'))
