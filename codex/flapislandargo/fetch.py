import csv,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
def fetch(r):
 p=Path('../raw')/Path(r['path']).name
 if p.name=='6901658_Rtraj.nc' and p.exists() and p.stat().st_size!=98393388:p.unlink()
 if p.exists() and p.read_bytes()[:3] in [b'CDF',b'\x89HD']:return
 q=subprocess.run(['curl','-fsSL','--retry','2','--max-time','180','https://data-argo.ifremer.fr/dac/'+r['path'],'-o',str(p)])
 if q.returncode or p.read_bytes()[:3] not in [b'CDF',b'\x89HD']:print('FAIL',r)
if __name__=='__main__':
 rows=sorted((r for r in csv.DictReader(open('selection.csv'))if r['pick']=='1'),key=lambda r:(r['bbox_profile'],r['adjacent_profile']),reverse=True)
 with ThreadPoolExecutor(5) as pool:list(pool.map(fetch,rows))
