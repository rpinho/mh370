import requests,concurrent.futures as cf
from pathlib import Path
raw=Path('../raw')
def one(z):
 i,u=z
 try:
  r=requests.get(u,timeout=16)
  print(i,u,r.status_code,len(r.content),r.content[:65],flush=True)
  if r.ok:(raw/i).write_bytes(r.content)
 except Exception as e:print(i,str(e)[:140],flush=True)
def run(d):
 with cf.ThreadPoolExecutor(6)as e:list(e.map(one,d.items()))
if __name__=='__main__':
 base='https://data.remss.com/ascat/'
 run(dict(ascat=base,test=base+'metopa/bmaps_v02.1/y2014/m05/ascat_20140501_v02.1.gz',testB=base+'MetopA/bmaps_v02.1/y2014/m05/ascat_20140501_v02.1.gz',testC=base+'metopa/',mirror='https://data.remss.com/windsat/bmaps_v07.0.1/y2014/m05/wsat_20140501v7.0.1.gz',doc='https://www.remss.com/missions/ascat/'))
