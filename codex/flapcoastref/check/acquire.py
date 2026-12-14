from pathlib import Path
import requests,concurrent.futures as cf
base='https://erddap.aoml.noaa.gov/gdp/erddap/'
tab=base+'tabledap/drifter_'
s3='https://noaa-oar-hourly-gdp-pds.s3.amazonaws.com/'
info={k+'.das':tab+k+'_qc.das' for k in ['hourly','6hour']}
def fetch(pair):
 name,url=pair
 path=Path('raw')/name
 if path.exists():return
 try:
  r=requests.get(url,timeout=110)
  print(name,r.status_code,len(r.content),flush=True)
  r.raise_for_status()
  path.write_bytes(r.content)
 except Exception as e:print(e,flush=True)
def many(urls):
 with cf.ThreadPoolExecutor(max_workers=4) as exc:list(exc.map(fetch,urls.items()))
if __name__=='__main__':many(info)
def url(k):
 fields='ID,WMO,time,latitude,longitude,err_lat,err_lon,ve,vn,typebuoy,deploy_date,end_date,end_lat,end_lon,drogue_lost_date,typedeath,DrogueCenterDepth,DrogueDetectSensor'
 if k=='hourly':fields+=',gap,location_type'
 return tab+k+'_qc.csv?'+fields+'&time>=2014-03-07T18:00:00Z&time<=2015-07-30T00:00:00Z&latitude>=-23.5&latitude<=-17.5&longitude>=53.5&longitude<=59.5'
data={k+'.csv':url(k)for k in ['hourly','6hour']}
if __name__=='__main__':many(data)
