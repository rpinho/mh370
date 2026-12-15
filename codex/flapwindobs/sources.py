from validationfetch import manifest
from fetch import *
files=manifest()
files['ws']='https://data.remss.com/windsat/bmaps_v07.0.1/y2014/m05/'
for p in ('','B'):
 for m in range(3,7):
  for i in range(calendar.monthrange(2014,m)[1]+1):
   d=p+f'2014{m:02d}'+(f'{i:02d}' if i else '')
   files[d+'.gz']=url(d)
with open('sources.tsv','w')as f:
 for name,u in sorted(files.items()):
  assert (raw/name).exists()
  print(raw/name,u,sep='\t',file=f)
