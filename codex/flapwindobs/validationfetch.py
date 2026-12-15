from fetch import *
def recover(pu):
 p,u=pu
 if not (raw/p).exists():
  r=requests.get(u,timeout=60);r.raise_for_status();(raw/p).write_bytes(r.content)
 return p
def manifest():
 files={'doc':'https://www.remss.com/missions/ascat/','wm':'https://www.remss.com/missions/windsat/','readme':'https://data.remss.com/ascat/readme_ascat.txt','official':'https://data.remss.com/ascat/ascat_bmap_support/verify_ascat/ascat_v02.1_daily_verify.txt','20071022.gz':'https://data.remss.com/ascat/metopa/bmaps_v02.1/y2007/m10/ascat_20071022_v02.1.gz'}
 files.update({f'W201405{d:02d}.gz':f'https://data.remss.com/windsat/bmaps_v07.0.1/y2014/m05/wsat_201405{d:02d}v7.0.1.gz' for d in range(1,32) if d not in (11,12,13)})
 return files
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as e:
  for p in e.map(recover,manifest().items()):print(p,flush=True)
