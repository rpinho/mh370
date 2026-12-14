import requests,pathlib,sys
from pathlib import Path
url='https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc'
def req(k,extra='',place='&latitude>=-28&latitude<=-8&longitude>=29&longitude<=61'):
 fields='ID,time,latitude,longitude,start_date,end_date,end_lat,end_lon,drogue_lost_date,typedeath,typebuoy'
 try:
  u=url+'.csv?'+fields+place+extra
  with requests.get(u,stream=True,timeout=130)as r:
   print(k,r.url,r.status_code,flush=True)
   if not r.ok: print(r.text[:700]);return
   n=0
   with open('../'+k,'wb')as f:
    for b in r.iter_content(512000):
     f.write(b);n+=len(b)
     if n%5120000==0:print(n,flush=True)
   print(n,flush=True)
 except Exception as e:print(str(e))
if __name__=='__main__':req('trial.csv','&time>=2015-01-01&time<2015-02-01')
