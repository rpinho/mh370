import hashlib,sys,subprocess
from pathlib import Path
import numpy as np, datetime as dt
def file(v):
 url='https://psl.noaa.gov/thredds/dodsC/Datasets/ncep.reanalysis2/gaussian_grid/'+v+'.10m.gauss.2014.nc.ascii?'+v+'[264:1:328][0:1:0][61:1:70][45:1:55]'
 f=Path(v+'2.txt')
 if not f.exists():
  subprocess.run(['curl','--http1.1','-gfsSL','--max-time','55',url,'-o',str(f)],check=True)
 print(v,hashlib.sha256(f.read_bytes()).hexdigest())
 return f.read_text()
if __name__=='__main__':
 for v in ['uwnd','vwnd']:
  data=file(v)
  print(data[:470],data[-360:])
