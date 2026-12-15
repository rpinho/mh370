import requests,concurrent.futures as cf,json,hashlib,pathlib,sys
def one(pair):
 k,url=pair
 f=pathlib.Path('../raw/'+k)
 if f.exists(): return
 row={'url':url}
 try:
  with requests.get(url,timeout=22,stream=True) as r:
   row.update(code=r.status_code,final=r.url)
   b=bytearray()
   for block in r.iter_content(65536):
    b.extend(block)
    if len(b)>15000000: row.update(truncated=True);break
   row.update(size=len(b),sha=hashlib.sha256(b).hexdigest())
   f.write_bytes(b)
 except Exception as e:row.update(error=str(e))
 print(k,row.get('code'),row.get('size'),row.get('error','')[:80],flush=True)
 f.with_suffix('.record').write_text(json.dumps(row))
def batch(u):
 with cf.ThreadPoolExecutor(5) as ex:list(ex.map(one,u.items()))
if __name__=='__main__':
 batch(dict(eocat='https://eocat.esa.int/eo-catalogue/collections/Radarsat-2',eocol='https://eocat.esa.int/eo-catalogue/collections?limit=1000',tsx='https://terrasar-x-archive.terrasar.com/',mda='https://gsiportal.mda.space/',dlr='https://geoservice.dlr.de/eoc/ogc/stac/v1/collections',eodms='https://www.eodms-sgdot.nrcan-rncan.gc.ca/wes/rapi/collections',cmr='https://cmr.earthdata.nasa.gov/search/collections.json?keyword=*Aquarius*&page_size=200',cosmo='https://catalog.e-geos.it/'))
