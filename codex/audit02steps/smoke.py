from experiment import solve
from paired import pair
import csv
for cap,path in [(0,'original'),(250,'cap'),(125,'cap'),(-2,'split'),(-3,'split')]:
 if cap in (-2,-3):
  from branch import split_solver as code
 else:code=solve
 x=code((7,'HA08s',cap,256,2.))
 ref=[r for r in csv.DictReader(open(path+'.csv'))if r['point']=='32.2S_0NM'and r['station']=='HA08s'and float(r['cap'])==cap]
 assert len(x)==len(ref)==2
 for a,b in zip(x,ref):assert abs(a['loss']-float(b['loss']))<1e-7
 if cap==125:
  for a,b in zip(x,pair((7,'HA08s',256,cap))):assert abs(a['loss']-b['loss'])<1.e-7
print('Study 02 original, two matched steps, both split-step controls and independent computation verified')
