from pathlib import Path
import requests,json,hashlib,concurrent.futures as cf
urls={'announce':'https://mh370.radiantphysics.com/2025/03/31/update-on-the-search-for-mh370/','published':'https://www.mh370search.com/2021/01/21/mh370-debris-drift-analysis/','img9':'https://mh370.radiantphysics.com/wp-content/uploads/2025/03/image-9.png','img10':'https://mh370.radiantphysics.com/wp-content/uploads/2025/03/image-10.png','atl':'https://www.atsb.gov.au/publications/2015/mh370-sonar-contacts/','gov':'https://data.gov.au/data/api/3/action/package_search?q=GA4426&rows=50','aodn2':'https://data.gov.au/data/api/3/action/package_show?id=6d94e2ba-6dc6-4726-b72d-09777a04034b','direct':'https://data.gov.au/data/dataset/6d94e2ba-6dc6-4726-b72d-09777a04034b'}
def grab(k):
 u=urls[k]
 try:
  z=requests.get(u,timeout=32)
  (Path('records')/k).write_bytes(z.content)
  print(k,z.status_code,len(z.content),flush=True)
  return [k,u,z.status_code,len(z.content),hashlib.sha256(z.content).hexdigest()]
 except Exception as exc:return [k,u,type(exc).__name__,0,None]
with cf.ThreadPoolExecutor(5)as pool:json.dump(list(pool.map(grab,urls)),open('extra.json','w'),indent=1)
