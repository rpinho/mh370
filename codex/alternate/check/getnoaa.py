from pathlib import Path
import subprocess,csv,hashlib
base='https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?'
dates='&time%3E=2014-03-08T00:00:00Z&time%3C=2014-03-24T18:00:00Z'
box='&latitude%3E=-40&latitude%3C=-30&longitude%3E=87.04&longitude%3C=101.04'
pref='ID,time,latitude,longitude,drogue_lost_date,typedeath'
fields=pref+',ve,vn,err_lat,err_lon,DrogueCenterDepth,typebuoy,WMO,deploy_date'
def grab(path,url):
 if not Path(path).exists():
  subprocess.run(['curl','--http1.1','--retry','2','--max-time','120','--max-filesize','2000000','--compressed','-fsSL',url,'-o',path+'.tmp'],check=True)
  Path(path+'.tmp').rename(path)
 print(path,hashlib.sha256(Path(path).read_bytes()).hexdigest(),flush=True)
def load_urls():
 urls={'sample.csv':base+pref+dates+box}
 grab('sample.csv',urls['sample.csv'])
 sel=sorted(set(row['ID'] for row in csv.DictReader(open('sample.csv')) if row['ID']))
 urls['tracks.csv']=base+fields+dates+'&ID=~%22'+'%7C'.join(sel)+'%22'
 grab('tracks.csv',urls['tracks.csv'])
 return urls
if __name__=='__main__':load_urls()
