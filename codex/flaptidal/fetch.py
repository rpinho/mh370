from urllib.parse import quote
from pathlib import Path
import subprocess, concurrent.futures
base='https://icdc.cen.uni-hamburg.de/thredds/dodsC/ftpthredds/hamtide/'
cons='2n k1 k2 m2 n2 o1 p1 q1 s2'.split()
def fetch(c):
    elevation=c.endswith('z')
    name=c[:-1]+'.hamtide11a.nc' if elevation else 'HAMcurrent11a_'+c+'.nc'
    variables=['AMPL','PHAS'] if elevation else ['UAMP','UPHA','VAMP','VPHA']
    for ext in ['das','ascii']:
        url=base+name+'.'+ext
        if ext=='ascii':url+='?'+quote(','.join(x+'[530:1:565][425:1:465]' for x in variables),safe=',:')
        subprocess.run(['curl','--retry','2','-fsSL',url,'-o','raw/'+c+'.'+ext],check=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
    list(pool.map(fetch,cons+['m2z','s2z','k1z','o1z']))
