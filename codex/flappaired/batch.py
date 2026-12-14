from setup import *
from concurrent.futures import ThreadPoolExecutor
import time
path=Path('../events'+Path.cwd().name);path.mkdir(exist_ok=True)
def job(q):
 seed,k,j=q
 a,d=prepare(64101+seed,k,j,500)
 b=np.array([[run(g,which,a,d)[:,4:]for g in variants.values()]for which in [0,1]])
 assert np.array_equal(b,b.astype('i2'))
 return b.astype('i2')
start=time.time()
with ThreadPoolExecutor(7) as ex:
 for seed in range(16):
  yy=np.array(list(ex.map(job,[(seed,k,j)for k in range(3) for j in range(31)])))
  yy=yy.reshape(3,31,2,4,500,4).transpose(2,3,0,1,4,5)
  p=path/f'seed{seed}.npy';np.save(p,yy);print(seed,hashlib.sha256(p.read_bytes()).hexdigest(),round(time.time()-start,1),flush=True)
