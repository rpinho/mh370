"""Second access path. DAP2 external data representation (network byte order)."""
import subprocess
import concurrent.futures
from urllib.parse import quote

def fetch(c):
    base='https://icdc.cen.uni-hamburg.de/thredds/dodsC/ftpthredds/hamtide/'
    query=','.join(v+'[546:1:549][439:1:451]' for v in ('UAMP','UPHA','VAMP','VPHA'))
    url=base+'HAMcurrent11a_'+c+'.nc.dods?'+quote(query,safe=',:')
    subprocess.run(['curl','--retry','2','-fsSL',url,'-o','raw/'+c+'.dods'],check=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    list(pool.map(fetch,'2n k1 k2 m2 n2 o1 p1 q1 s2'.split()))
