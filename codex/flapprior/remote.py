import subprocess,concurrent.futures
from pathlib import Path
p=Path('../raw')
links={f'catalog{j}':f'https://{host}/erddap/search/index.csv?page=1&itemsPerPage=200&searchFor=particulate%20organic%20carbon'for j,host in enumerate(['oceanwatch.pifsc.noaa.gov','coastwatch.pfeg.noaa.gov','coastwatch.noaa.gov','upwell.pfeg.noaa.gov'])}
links['cmr']='https://cmr.earthdata.nasa.gov/search/collections.json?keyword=MODIS%20Aqua%20POC%208-Day&page_size=80'
links['poc']='https://oceandata.sci.gsfc.nasa.gov/ob/getfile/AQUA_MODIS.20140314_20140321.L3m.8D.POC.poc.4km.nc'
def get(i):
 name,url=i
 if (p/name).exists():return
 s=subprocess.run(['curl','-LsS','--max-time','50','--max-filesize','70000000',url,'-o',str(p/name),'-w','%{response_code} %{size_download}'],capture_output=True)
 print(name,s.stdout.decode(),s.returncode,flush=True)
with concurrent.futures.ThreadPoolExecutor(4)as pool:list(pool.map(get,links.items()))
