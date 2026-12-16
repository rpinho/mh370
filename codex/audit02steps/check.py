import csv,numpy as np
from experiment import solve
from paired import pair
def expected(path,n,step):
 return [float(r['loss'])for r in csv.DictReader(open(path+'.csv'))if r['point']=='32.2S_0NM'and r['station']=='HA08s'and float(r['cap'])==step and int(r['n'])==n and float(r['dr'])==2]
for n,step,path in [(256,0,'original'),(256,250,'cap'),(256,125,'cap'),(256,62.5,'paired'),(256,31.25,'paired'),(512,15.625,'paired'),(512,7.8125,'fine')]:
 vals=expected(path,n,step)
 assert len(vals)==2,(path,n,step,vals)
 result=[row['loss'] for row in (solve((7,'HA08s',step,n,2.)) if step>=125 or not step else pair((7,'HA08s',n,step)))]
 np.testing.assert_allclose(result,vals,rtol=0,atol=1e-6)
 if step in (250,125):
  np.testing.assert_allclose(result,[row['loss'] for row in pair((7,'HA08s',n,step))],rtol=0,atol=1e-6)
 print(n,step,*np.round(result,5),flush=True)
