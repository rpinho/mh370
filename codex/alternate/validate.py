"""Check each ASCII spot against decoded packed DAP2 values and test baseline replay."""
import csv,re,hashlib
from compare import field
from pathlib import Path
from deeper import *
from fetch import base as baseURL
import numpy as np
from sensitivity import save
for year in [2020,2023]:
 for v in ['u','v']:
  n=f'{year}_{v}'
  s=Path(n+'.ascii').read_text()
  expected=np.array([np.fromstring(x,sep=',') for x in re.findall(r'^\[\d+\]\[0\]\[\d+\], (.+)$',s,re.M)]).reshape(2,2,2)
  (t,y,x),uv=field(year,v)
  decoded=uv[1:3,393-349:395-349,921-869:923-869]/np.float32(3.051851e-4)
  assert np.max(abs(decoded-expected))<1e-5
  assert np.allclose(t[1:3],[12.,36.])
  assert np.allclose(y[44:46],[-35.6,-35.5]) and np.allclose(x[52:54],[92.2,92.3])
  print(n,'ASCII and binary subgrid match 8/8')
base={ (r['name'],r['windage']):r for r in csv.DictReader(open('framed.csv'))}
run=list(csv.DictReader(open('comparison.csv')))
assert len(run)==216
control=[r for r in run if r['model']=='HYCOM' and r['wind']=='R1']
assert len(control)==36
for r in control:
 b=base[r['site'],r['windage']]
 assert b['closest']==r['closest'] and float(b['closest_km'])==float(r['closest_km'])
print('HYCOM R1 control distances match 36/36 at full CSV precision')
for name in ['HYCOM','BRAN2020','BRAN2023']:
 for w in ['R1','R2']:
  subset=[r for r in run if r['model']==name and r['wind']==w]
  for metric in ['closest','closest5']:
   k=min(subset,key=lambda z:float(z[metric+'_km']))
   print(name,w,metric,k['site'],k['windage'],k[metric],k[metric+'_km'])
sources=dict(**queries,**deep,**spot)
for y in [2020,2023]:
 for v in ['u','v']:
  name=v if y==2020 else ('b23' if v=='u' else 'b23v')
  sources[name+'.das']=src(y,v)+'.das'
 sources['axes' if y==2020 else 'b23.axes']=src(y,'u')+axes
sources['license.txt']=baseURL+'fileServer/gb6/BRAN/BRAN2020/license.txt'
out=[]
for name,url in sources.items():
 data=Path(name).read_bytes()
 out.append(dict(filename=name,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),url=url))
save('sources.csv',out)
print('source bytes',sum(x['bytes'] for x in out))
obs={(q['ID'],q['time']):q for q in csv.DictReader(open('noaa_tracks.csv')) if q['ID']}
for r in csv.DictReader(open('buoys.csv')):
 for timestamp,prefix in [('start','start'),('end','obs')]:
  q=obs[(r['ID'],r[timestamp])]
  assert q['DrogueCenterDepth']=='15 m' and q['drogue_lost_date']>r['end']
  assert float(q['latitude'])==float(r[prefix+'_lat']) and float(q['longitude'])==float(r[prefix+'_lon'])
print('All NOAA positions and recorded drogue depths checked against archive.')
