from fetch import *
def paths():
 for tag,k in [('A','AMSR2-REMSS-L3U-v8.2'),('G','GMI-REMSS-L3U-v8.2a')]:
  x=json.load(open(p/(k+'.json')))['feed']['entry']
  for v in x:
   day=int(v['title'][6:8])
   if not 6<=day<=25:continue
   u,=[z['href'] for z in v['links'] if z['href'].startswith('https://archive.podaac.earthdata.nasa.gov/podaac-ops-cumulus-protected/'+k+'/') and z['href'].endswith('.nc')]
   yield p/f'{tag}{day:02}.nc',u
def get(z):
 f,u=z
 if f.exists():return
 r=requests.get(u,headers={'Authorization':'Bearer '+(Path.home()/'.config/earthdata/token').read_text().strip()},timeout=90)
 if r.ok and r.content.startswith((b'\x89HDF',b'CDF')):f.write_bytes(r.content)
 print(f.name,r.status_code,len(r.content),flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as ex:list(ex.map(get,paths()))
