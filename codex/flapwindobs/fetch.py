import gzip,concurrent.futures as cf,requests,calendar,time
from pathlib import Path
raw=Path('../raw')
def url(d):
 if d.startswith('B'):return url(d[1:]).replace('metopa','metopb').replace('/ascat_','/ascatb_')
 root='https://data.remss.com/ascat/metopa/bmaps_v02.1/y2014/'
 return root+'m'+d[4:6]+'/ascat_'+d+'_v02.1.gz'
def one(d):
 p=raw/(d+'.gz')
 for i in range(3):
  try:
   if p.exists():z=p.read_bytes()
   else:
    r=requests.get(url(d),timeout=30)
    r.raise_for_status()
    z=r.content
   assert len(gzip.decompress(z))==(10 if len(d.lstrip("B"))>6 else 4)*720*1440
   if not p.exists():p.write_bytes(z)
   print(d,len(z),flush=True);return
  except Exception as e:print('retry',d,e,flush=True);time.sleep(i+1)
 print('FAILED',d,flush=True)
if __name__=='__main__':
 dates=[f'2014{m:02d}'+(f'{i:02d}'if i else '')for m in (5,3,4,6) for i in range(calendar.monthrange(2014,m)[1]+1)]
 import sys
 if "B" in sys.argv:dates=["B"+d for d in dates]
 with cf.ThreadPoolExecutor(4)as e:list(e.map(one,dates))
