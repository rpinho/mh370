from pathlib import Path
import hashlib,json,requests,concurrent.futures
links={'swac.pdf':'https://swac-sudreunion.re/wp-content/uploads/2020/05/modelisation-rejet.pdf',
'reg.pdf':'https://energies-reunion.com/wp-content/uploads/2025/05/2019-10-15_SREMER_phase1__2_v5_BDef.pdf',
'stacot':'https://www.osureunion.fr/les-stations-dobservation/octopus/parametres-mesures/',
'moi':'https://moi.govmu.org/online_db/datamapping.html',
'moicat':'https://moigeonetwork.mu/',
'moirpt.pdf':'https://iho.int/uploads/user/Inter-Regional%20Coordination/RHC/NIOHC/NIOHC19/NIOHC19-15.1n-Mauritius_National_Report.pdf',
'shom':'https://www.pigma.org/geonetwork/bordeaux_metropole_dir_info_geo/api/records/cf48dc5c-e233-4ffc-b258-4f7a20130544',
'osmc':'https://osmc.noaa.gov/erddap/info/osmc_rt_60day/index.json',
'cora':'https://data.marine.copernicus.eu/product/INSITU_GLO_PHY_UV_DISCRETE_MY_013_044/description'}
def get(kv):
 k,u=kv;f=Path('raw')/k;j=Path('raw')/(k+'.meta.json')
 if j.exists():return
 m=dict(key=k,source=u)
 try:
  with requests.get(u,timeout=30,stream=True)as r:
   m.update(status=r.status_code,url=r.url,ctype=r.headers.get('Content-Type'))
   if r.ok:
    b=bytearray()
    for d in r.iter_content(512000):
     b+=d
     if len(b)>210000000:raise ValueError('210MB size limit')
    f.write_bytes(bytes(b));m.update(length=len(b),sha256=hashlib.sha256(b).hexdigest())
 except Exception as e:m['error']=str(e)[:300]
 print(k,m.get('status'),m.get('length'),m.get('error'),flush=True)
 j.write_text(json.dumps(m,indent=2)+'\n')
def run(d):
 with concurrent.futures.ThreadPoolExecutor(5)as p:list(p.map(get,d.items()))
if __name__=='__main__':run(links)
