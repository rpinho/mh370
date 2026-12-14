from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
def get(k):
 v,i=k
 root='https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis'+('2' if i==2 else '')+'/pressure/'
 uri=root+v+'.2014.nc.ascii?'+v+'[264:1:265][0:1:10][44:1:55][33:1:44]'
 p=Path(f'R{i}_{v}.txt')
 if not p.exists():
  s=subprocess.run(['curl','--http1.1','-gfsSL','--max-time','45','--retry','2','--max-filesize','500000',uri],capture_output=True)
  print(s.returncode,uri,s.stderr[:80],len(s.stdout),flush=True)
  if s.returncode==0 and b'.time' in s.stdout:p.write_bytes(s.stdout)
with ThreadPoolExecutor(4) as t:list(t.map(get,[(v,i)for i in [2,1]for v in ['air','uwnd','vwnd','hgt']]))
