from pathlib import Path
import subprocess,sys,hashlib
from concurrent.futures import ThreadPoolExecutor
if sys.flags.optimize:raise RuntimeError('Assertions required')
for line in Path('SHA256SUMS').read_text().splitlines():
 digest,name=line.split('  ')
 assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest,name
def run(name):
    p=subprocess.check_output([sys.executable,'-B',name+'.py'])
    dest={'original':'registration.txt','study':'summary.txt','centroids':'centroids.csv'}.get(name,name+'.txt')
    assert p==Path(dest).read_bytes(),name
    return name+' matches'
print(run('bench'))
with ThreadPoolExecutor(3)as ex:
 for msg in ex.map(run,['original','study','shapes','regional','independent','centroids']):print(msg)
