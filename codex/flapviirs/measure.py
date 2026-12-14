from fetch import items,raw,bands,days,years
import numpy as np
import csv,re,json,hashlib
from pathlib import Path
lat=90-(np.arange(3048,3096)+.5)/24
lon=(np.arange(6456,6576)+.5)/24-180
W=np.outer(-np.diff(np.sin(np.deg2rad(np.linspace(-37,-39,49)))),np.full(120,np.pi/4320))*6371.0088**2
def field(n,b,u):
 for ext in ['das','dods','ascii']:
  p=raw/f'{n}.{ext}'
  if not p.exists():return None
  j=json.loads((raw/f'{n}.{ext}.json').read_text())
  assert j['url'].startswith(u+'.'+ext) and j['code']==200 and j['sha']==hashlib.sha256(p.read_bytes()).hexdigest()
 m=(raw/(n+'.das')).read_text(); head=m.split('    lat {')[0]
 def get(k,s=m):
  return re.search(r'\b'+k+r' ([^;]+);',s).group(1).strip('"')
 assert get('instrument')=='VIIRS' and get('platform')=='Suomi-NPP' and get('product_name')==u.split('/')[-1]
 v=get('processing_version')
 label=get('temporal_range')
 assert int(get('_FillValue',head))==-32767
 lo,hi,scale,offset=(50,30000,.0002,0) if b=='Kd_490' else (-32000,-27000,.2,6400)
 assert lo==int(get('valid_min',head)) and hi==int(get('valid_max',head))
 assert np.isclose(float(get('scale_factor',head)),scale,rtol=1e-7) and float(get('add_offset',head))==offset
 h,r=(raw/(n+'.dods')).read_bytes().split(b'Data:\n')
 assert f'Int16 {b}[lat = 50][lon = 122]'.encode() in h and u.split('/')[-1].encode() in h
 off=0;arr=[]
 for k,s in enumerate([6100,50,122]):
  assert (np.frombuffer(r,'>i4',2,offset=off)==s).all()
  arr.append(np.frombuffer(r,'>f4' if k else '>i4',s,offset=off+8).astype(float));off+=8+4*s
 assert off==len(r)
 a,y,x=arr
 assert np.max(abs(lat-y[1:-1]))<1e-5 and np.max(abs(lon-x[1:-1]))<1.1e-5
 q=a.reshape(50,122)[np.ix_((y>=-39)&(y<=-37),(x>=89)&(x<=94))]
 assert q.shape==W.shape
 data=convert(q,b)
 return data,dict(version=v,period=label,start=get('time_coverage_start'),end=get('time_coverage_end'),units=get('units',head),fill=(q==-32767).sum(),outside=np.sum(~np.isfinite(data)&(q!=-32767)),url=u)
def convert(q,b):
 if b=='Kd_490': return np.where((q>=50)&(q<=30000),q/5000,np.nan)
 assert b=='poc'
 return np.where((q>=-32000)&(q<=-27000),(q+32000)/5,np.nan)
def avg(v,w=W):
 ok=np.isfinite(v)
 return np.average(v[ok],weights=w[ok]) if ok.any() else np.nan
def coverage(v):
 return np.sum(W[np.isfinite(v)])/np.sum(W)
def stats(v):
 ok=np.isfinite(v)
 return dict(valid=int(ok.sum()),coverage=coverage(v),mean=avg(v),median=np.median(v[ok]) if ok.any() else np.nan,uniform=np.mean(v[ok]) if ok.any() else np.nan)
def save(name,rows):
 with open(name+'.csv','w') as f:
  writer=csv.DictWriter(f,list(rows[0].keys()),lineterminator='\n');writer.writeheader()
  for r in rows:writer.writerow({k:f'{v:.10f}' if isinstance(v,float) else v for k,v in r.items()})
def read():
 data={};records={};missing=[]
 for n,b,u in items():
  v=field(n,b,u)
  if v is None:
   missing.append(n);continue
  z,r=v
  data[n]=z
  records[n]=dict(name=n,**stats(z),**r)
 for n,z in data.items():
  other=n.rsplit('_',1)[0].split('_')
  peer='_'.join(n.split('_')[:2])+'_'+('poc' if n.endswith('490') else 'Kd_490')
  j=np.where(np.isfinite(data.get(peer,np.nan)),z,np.nan)
  records[n].update(joint=avg(j),joint_fraction=coverage(j))
 print('products complete',len(data),'missing',missing)
 Path('missing.txt').write_text('\n'.join(missing)+'\n')
 save('products',list(records.values()))
 return data,records
if __name__=='__main__':read()
