from pathlib import Path
import json,zipfile,xml.etree.ElementTree as et,csv,numpy as np
from datetime import datetime
from pyproj import Geod
G=Geod(ellps='WGS84')
def dist(x,y):
 a,b=np.broadcast_arrays(np.asarray(x),np.asarray(y))
 return np.asarray(G.inv(a[...,0].copy(),a[...,1].copy(),b[...,0].copy(),b[...,1].copy())[2])/1852
def get(k):
 if k=='J':
  path='phase3.js';start,end='2025-12-31','2026-01-24'
  with zipfile.ZipFile('phase3.zip')as f:root=et.fromstring(f.read(next(q for q in f.namelist()if q.startswith('ARM'))))
 else:
  path='current.js';start,end='2026-12-01'if k=='D'else'2026-12-07','2026-12-14'
  root=et.parse('current.kml')
 js=Path(path).read_text()
 assert js.startswith('parse(')
 obj,n=json.JSONDecoder().raw_decode(js,6)
 assert js[n:].strip() in ('),8)',')',',8)',');',',8);'),repr(js[n:])
 raw=list(obj['data'].values())[0]
 pos={}
 for item in root.findall('.//{*}Placemark'):
  z=item.find('.//{*}when')
  if z is None:continue
  key=z.text.replace('T',' ')
  if not start<=key<end:continue
  rawcoord=item.find('.//{*}coordinates').text
  coord=tuple(map(float,rawcoord.split(',')[:2]))
  style=int(item.find('{*}styleUrl').text[1:])
  assert key not in pos
  pos[key]=(coord,style)
 rows=[r for r in raw if start<=r[0]<end]
 if len(pos)!=len(rows):print([r for r in rows if r[0]not in pos]);
 if k!='J':
  assert rows[-1][0]=='2026-12-13 21:00Z' and list(pos)==[r[0]for r in rows[:-1]]
  pos[rows[-1][0]]=((rows[-1][2],rows[-1][1]),-1)
 assert list(pos)==[r[0]for r in rows],(len(pos),len(rows))
 assert all(pos[r[0]][0]==(r[2],r[1]) for r in rows)
 stamp=np.array([datetime.strptime(t,'%Y-%m-%d %H:%MZ')for t in pos])
 xy=np.array([q[0]for q in pos.values()]); hours=np.array([(t-stamp[0]).total_seconds()/3600 for t in stamp])
 prior=raw[raw.index(rows[0])-1]
 return stamp,xy,hours,rows,prior,pos
if __name__=='__main__':
 for k in ['J','D','D7']:
  stamp,xy,t,r,p,pos=get(k)
  dt=np.diff(t)
  assert np.all(dt==dt[0])
  rate=dist(xy[:-1],xy[1:])/dt
  print(k,len(t),stamp[0],stamp[-1],'max',rate.max(),'prior',dist(xy[0],[p[2],p[1]])/dt[0])
  for key in set(x[-1]for x in r):
   ids=[i for i in range(1,len(r))if r[i][-1]==key]
   print('key',key,len(ids),'styles',np.unique([pos[r[i][0]][1]for i in ids],return_counts=True),'kn min,max',rate[np.array(ids)-1].min(),rate[np.array(ids)-1].max())
