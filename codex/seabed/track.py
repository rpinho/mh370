"""CAPTION vessel records proximity, including transit. No inference of AUV operations."""
import json,subprocess,csv,numpy as np
from datetime import datetime
from pathlib import Path
from compare import targets,pyproj,s
from extra import extra
sha='3e88c149b2a5e3a6bc64f89bc598e380b1e4585f'
def read(k):
 f=Path(k+'.js')
 if not f.exists():
  subprocess.run(['curl','-fsSL',f'https://raw.githubusercontent.com/trise5631/trise5631.github.io/{sha}/{f.name}','-o',str(f)],check=True)
 return json.JSONDecoder().raw_decode(f.read_text().split('(',1)[1])[0]['data']
results=[]
for key,(x,y) in dict(targets,**extra,Wbest=(91.24056,-35.69682),SEbest=(92.435,-35.87045),Ebest=(92.64389,-35.71682)).items():
 proj=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True)
 for group in ['sc','phase']:
  records=[]
  for f in range(1,5 if group=='sc' else 4):
   for vessel,rows in read(group+str(f)).items():
    for r,b in zip(rows,rows[1:]):
     t,u=(datetime.strptime(z[0],'%Y-%m-%d %H:%MZ') for z in (r,b))
     if (u-t).total_seconds()!=3600:continue
     if abs(x-r[2])>3 or abs(y-r[1])>3:continue
     p,q=proj.transform(r[2],r[1]),proj.transform(b[2],b[1])
     line=s.LineString([p,q])
     records.append([line.distance(s.Point(0,0))/1000,line.length/1000,r[0],vessel])
  for maxspeed in [50,8]:
   allowed=[rec for rec in records if rec[1]<maxspeed]
   if allowed:
    a,b,c,d=min(allowed)
    results.append([key,group,maxspeed,round(a,3),round(b,3),c,d])
with open('track.csv','w') as f:
 w=csv.writer(f);w.writerow(['site','track','max_speed_kmph','km_to_line','kmph','start_utc','ship']);w.writerows(results)
