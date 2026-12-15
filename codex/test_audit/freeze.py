"""Optional refresh from project outputs. Offline replay only needs initial snapshots."""
from pathlib import Path
from shutil import copyfile
import csv
w=Path('../../weatherflight')
d=Path('../../dynamics')
def snapshot(src,filename,q):
 with open(src) as f,open(filename,'w') as target:
  r=csv.DictReader(f);writer=csv.DictWriter(target,r.fieldnames,lineterminator='\n')
  writer.writeheader();writer.writerows(row for row in r if q(row))
def include(r):
 return r['site'] in ('A','control_36.0') and r['mode'] in ('ground','track','heading')
for name in ('results','radar','refined'):
 snapshot(w/(name+'.csv'),name+'.csv',include)
snapshot(d/'earlier.csv','starts.csv',lambda r:r['mode']=='fixed' and r['name'] in ('A','control_36.0'))
copyfile(d/'c6.csv','c6.csv')
for p in ['R1','R2']:
 for field in ['air','uwnd','vwnd']:
  name=p+'_'+field+'.txt'
  copyfile(w/name,name)
snapshot(w/'constrained.csv','constrained.csv',include)
for src,dst in [('turns','smooth_radar'),('offset','smooth_offset')]:
 snapshot(w/(src+'.csv'),dst+'.csv',include)
