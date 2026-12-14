from pathlib import Path
import requests,concurrent.futures as cf,hashlib,json
urls={'eto.dods':'https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO1_Ice_g_gmt4.nc.dods?z[2700:1:4200][15480:1:18120]','operator.pdf':'https://www.gebco.net/sites/default/files/documents/gebco_sym19_hesling_oceaninfnty.pdf'}
for n in (30,60):
 for e in (60,90,120):
  key=f'S{n}E{e:03}.earth_relief_01m_g.jp2'
  urls[key]='https://oceania.generic-mapping-tools.org/server/earth/earth_relief/earth_relief_01m_g/'+key
def get(k):
 try:
  p=Path(k);u=urls[k]
  if not p.exists():
   r=requests.get(u,timeout=45);r.raise_for_status();p.write_bytes(r.content)
  print(k,p.stat().st_size,p.read_bytes()[:24],flush=True)
  return [k,u,hashlib.sha256(p.read_bytes()).hexdigest()]
 except Exception as exc:print(str(exc),flush=True);return [k,u,None]
with cf.ThreadPoolExecutor(4)as pool:json.dump(list(pool.map(get,urls)),open('retrieved.json','w'),indent=1)
