import json,subprocess,concurrent.futures as cf,xml.etree.ElementTree as et
from pathlib import Path
URL={}
for k in ['VIIRS-DNB-SDR','VIIRS-DNB-GEO','VIIRS-DNB-RDR','VIIRS-DNB-SDR-Reprocessed']:
 for s in ('2014/03/07/',''):
  URL[k+('date' if s else 'ctl')+'.xml']='https://noaa-nesdis-snpp-pds.s3.amazonaws.com/?list-type=2&prefix='+k+'/'+s+'&max-keys=5'
URL['root.xml']='https://noaa-nesdis-snpp-pds.s3.amazonaws.com/?list-type=2&delimiter=/'
for k in ('VNP01','VNP02DNB','VNP03DNB','VNP46A1','VNP01DNB','VNP02DNB_NRT','VNP01_NRT','VNP02DNB_C1','VNP46A2','VNP46A1_NRT'):
 URL[k+'.json']='https://cmr.earthdata.nasa.gov/search/granules.json?short_name='+k+'&bounding_box=94.00,5.20,94.25,5.48&temporal=2014-03-07T18:50:00Z,2014-03-07T19:00:00Z&page_size=50'
def get(pair):
 k,u=pair;p=Path(k)
 if not p.exists():
  z=subprocess.run(['curl','-sfL','--max-time','45',u,'-o',k,'-w','%{http_code}'],capture_output=True)
  if z.returncode:print(k,z.stdout);return
 if k.endswith('.json'):print(k,[r['title'] for r in json.loads(p.read_text())['feed']['entry']])
 if k.endswith('.xml'):print(k,[e.text for e in et.parse(p).iterfind('.//{*}Key')][:1])
if __name__=='__main__':
 with cf.ThreadPoolExecutor(6)as pool:list(pool.map(get,URL.items()))
 json.dump(URL,open('urls.json','w'),indent=1)
