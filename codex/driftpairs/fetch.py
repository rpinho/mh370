from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess
def download(x):
 url='https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,drogue_lost_date,typedeath,end_lat,end_lon,end_date,deploy_date&time%3E=1990-01-01T00:00:00Z&time%3C=2024-12-31T18:00:00Z&latitude%3E=-35&latitude%3C=-22&longitude%3E='+str(x)+'&longitude%3C='+str(x+6)
 p=Path('gate'+str(x)+'.csv')
 assert not p.exists()
 p.with_suffix('.url').write_text(url+'\n')
 subprocess.run(['curl','-fsSL','--compressed','--retry','2','--max-time','130','--http1.1',url,'-o',str(p)+'.tmp'],check=True)
 Path(str(p)+'.tmp').rename(p)
with ThreadPoolExecutor(2) as pool:list(pool.map(download,[110,104]))
