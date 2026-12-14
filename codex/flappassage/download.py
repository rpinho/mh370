import requests,concurrent.futures
from pathlib import Path
base='https://www.aoml.noaa.gov/'
income={
'dir.html':base+'ftp/pub/phod/buoydata/',
'meta.html':base+'phod/gdp/interpolated/meta/field_description.php',
'data.html':base+'phod/gdp/interpolated/data/field_description.php',
'metaall.html':base+'phod/gdp/interpolated/meta/all.php',
'ctrl.json':'https://erddap.aoml.noaa.gov/gdp/erddap/info/drifter_6hour_qc/index.json',
'coast.zip':'https://naturalearth.s3.amazonaws.com/10m_physical/ne_10m_coastline.zip'}
def fetch(k):
 dest=Path('raw')/k
 if dest.exists():return
 try:
  r=requests.get(income[k],timeout=30);print(k,r.status_code,len(r.content),flush=True)
  if r.ok:dest.write_bytes(r.content)
 except Exception as e:print(str(e))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5)as e:list(e.map(fetch,income))
