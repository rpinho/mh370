import requests,concurrent.futures as cf,datetime as dt,json,hashlib
from pathlib import Path
p=Path('../raw')
def search(k):
 u='https://cmr.earthdata.nasa.gov/search/granules.json?short_name='+k+'&page_size=500&bounding_box=88,-39,96,-32&temporal=2014-03-06T00:00:00Z,2014-03-25T23:59:59Z'
 r=requests.get(u,timeout=30);r.raise_for_status();v=r.json()['feed']['entry'];print(k,len(v),[i['title'] for i in v[:2]])
 (p/(k+'.json')).write_bytes(r.content)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(search,['AMSR2-REMSS-L3U-v8.2','GMI-REMSS-L3U-v8.2a','AMSR2-REMSS-L3U-v8a','AMSR2-REMSS-L3U-v8.2a']))
