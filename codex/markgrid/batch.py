import os,sys,concurrent.futures,subprocess
from pathlib import Path
Path('seeds').mkdir(exist_ok=True)
def one(job):
 i,j=job
 logfile=Path('seeds',f'{j}_{i}.log')
 with logfile.open('w') as f:subprocess.run([sys.executable,'-B','seed.py',str(i),str(j)],check=True,stdout=f,stderr=f,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',OMP_NUM_THREADS='1'))
 print(logfile.read_text().splitlines()[-1],flush=True)
with concurrent.futures.ThreadPoolExecutor(6)as pool:list(pool.map(one,[(i,j)for j in range(5)for i in range(2)]))
