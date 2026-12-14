from pathlib import Path
import datetime as dt,subprocess,time,csv,hashlib
DAYS=[dt.date(2014,i,19)for i in [3,6,9,12]]+[dt.date(2015,3,19)]
def run():
 out=[]
 raw=Path('buoys');raw.mkdir(exist_ok=True)
 for date in DAYS:
  for days in [0,30,90]:
   day=date+dt.timedelta(days=days)
   dest=raw/(str(day)+'.csv')
   url='https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,drogue_lost_date,typedeath,DrogueCenterDepth,typebuoy,WMO,deploy_date&time='+str(day)+'T00:00:00Z&latitude%3E=-60&latitude%3C=10&longitude%3E=15&longitude%3C=145'
   if not dest.exists():
    tmp=dest.with_suffix('.tmp')
    subprocess.run(['curl','--http1.1','-fsS','--max-time','60','--retry','2','--compressed',url,'-o',str(tmp)],check=True)
    assert tmp.read_bytes().startswith(b'ID,time')
    tmp.rename(dest);time.sleep(.25)
   b=dest.read_bytes()
   print(day,len(b),flush=True)
   out.append([str(dest),hashlib.sha256(b).hexdigest(),url])
 with open('sources.csv','w') as f:
  w=csv.writer(f);w.writerow(['file','sha256','url']);w.writerows(out)
if __name__=='__main__':run()
