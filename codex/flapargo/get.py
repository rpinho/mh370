import csv, gzip, concurrent.futures as cf
from pathlib import Path
import requests
from pyproj import Geod
G=Geod(ellps='WGS84')
base='https://data-argo.ifremer.fr/'
def source(tag):
 with gzip.open('../raw/ar_index_global_'+tag+'.gz','rt')as f:
  for r in csv.DictReader(s for s in f if not s.startswith('#')):yield r
def dist(x,y):return G.inv(92.25,-35.555,float(x),float(y))[2]/1000
def screening():
 profiles=[]
 for r in source('prof'):
  if not '20140201'<=r['date']<'20140501' or not r['longitude'] or not r['latitude']:continue
  d=dist(r['longitude'],r['latitude'])
  if d<=850:profiles.append((r['file'],r['date'],d))
 active={'/'.join(path.split('/')[:2]) for path,date,d in profiles}
 bounded={}
 for r in source('traj'):
  lat0,lat1,lon0,lon1=[r[k]for k in ['latitude_min','latitude_max','longitude_min','longitude_max']]
  if all([lat0,lat1,lon0,lon1]) and (float(lat0)>-30.95 or float(lat1)<-40.2 or float(lon0)>98.3 or float(lon1)<86.2):continue
  k=r['file'].rsplit('/',1)[0]
  if k in active:bounded.setdefault(k,[]).append(r['file'])
 with open('select.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(('profile','date','distance','traj'))
  for p,date,d in profiles:w.writerow([p,date,round(d,3),' '.join(bounded.get(p.split('/profiles')[0],[]))])
 print(len(profiles),len(active),len(bounded))
 return sorted(x for group in bounded.values()for x in group)
def download(path):
 p=Path('../raw')/Path(path).name
 if p.exists():return
 r=requests.get(base+'dac/'+path,timeout=60);r.raise_for_status()
 assert r.content[:3] in [b'CDF',b'\x89HD']
 p.write_bytes(r.content)
if __name__=='__main__':
 paths=screening();print(len(paths))
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(download,paths))
