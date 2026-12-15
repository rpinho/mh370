from pathlib import Path
import subprocess,csv,hashlib
url='https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?'
def grab(name,url):
 p=Path(name)
 if not p.exists():
  subprocess.run(['curl','--http1.1','--retry','2','--connect-timeout','12','--max-time','160','--compressed','-fsSL',url,'-o',name+'.temp'],check=True)
  Path(name+'.temp').rename(name)
 print(name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
 grab('near.csv',url+'ID,time,latitude,longitude,drogue_lost_date,typedeath&time%3E=1990-01-01T00:00:00Z&time%3C=2024-12-31T18:00:00Z&latitude%3E=-39&latitude%3C=-31&longitude%3E=88&longitude%3C=97')
 grab('march.csv',url+'ID,time,latitude,longitude,drogue_lost_date,typedeath&time=2014-03-08T00:00:00Z&latitude%3E=-55&latitude%3C=-15&longitude%3E=65&longitude%3C=116')
 from cohort import ids
 sel=ids()
 for j in range(0,len(sel),80):
  names='%7C'.join(sel[j:j+80])
  grab(f'tracks{j}.csv', url+'ID,time,latitude,longitude,drogue_lost_date,typedeath&ID=~%22'+names+'%22')
