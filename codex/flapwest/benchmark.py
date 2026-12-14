from time import perf_counter
import numpy as np,west as w,resource,sys
r=np.random.default_rng(259)
x=r.uniform(110,124,1000000);y=r.uniform(-36,-18,1000000)
for m in ('mainland','islands','all'):
 for function in (w.within,w.distance_km,w.on_land):
  function(x[:1],y[:1],mode=m)
  t=perf_counter();v=function(x,y,mode=m)
  print(m,function.__name__,len(x),round(perf_counter()-t,3),'s',int(v.sum()))
print('peak MiB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024/(1024 if sys.platform=='darwin' else 1),2))
