from geo import *
from numcodecs import blosc
from pathlib import Path
import datetime as dt,json,csv,hashlib
path=Path('../../flapcoastref/src/raw')
origin='https://noaa-oar-hourly-gdp-pds.s3.amazonaws.com/'
base={'zalt':origin+'latest/gdp-v2.01.1.zarr/', 'z6':origin+'experimental/gdp6h_ragged_sep23.zarr/'}
def stamp(s):return int(dt.datetime.fromisoformat(s).timestamp()/3600)
def label(t):return dt.datetime.fromtimestamp(int(t)*3600,dt.timezone.utc).strftime('%Y-%m-%dT%H:00Z')
start,end=stamp('2014-03-08T00:00Z'),stamp('2015-07-30T00:00Z')
def freeze():
 with open('manifest.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['name','sha256','bytes','URL'])
  for name in ['gsh.zip',*sorted(f.name for f in path.glob('zalt*')),*sorted(f.name for f in path.glob('z6*')if not 'date' in f.name)]:
   file=path/name
   if name=='gsh.zip':url='https://ftp.soest.hawaii.edu/gshhg/gshhg-shp-2.3.7.zip'
   elif name.endswith('.json'):url=base[name[:-5]]+'.zmetadata'
   else:
    k,field,n=name.split('-');url=base[k]+field+'/'+n
   w.writerow([name,hashlib.sha256(file.read_bytes()).hexdigest(),file.stat().st_size,url])
def verify():
 for r in csv.DictReader(open('manifest.csv')):assert hashlib.sha256((path/r['name']).read_bytes()).hexdigest()==r['sha256']
def read(k):
 m=json.load(open(path/(k+'.json')))['metadata']
 assert m['drogue_status/.zattrs']['flag_meanings']=='drogued, undrogued'
 assert m['drogue_status/.zattrs']['flag_values']=='1,0'
 assert m['time/.zattrs']['units']=='seconds since 1970-01-01 00:00:00'
 def step(f):return m[f+'/.zarray']['chunks'][0]
 def chunk(f,i=0):
  b=blosc.decompress((path/f'{k}-{f}-{i}').read_bytes())
  return np.frombuffer(b,dtype=m[f+'/.zarray']['dtype'])
 ids=chunk('id');lengths=chunk('rowsize');stop=lengths.astype('i8').cumsum()
 assert len(set(ids))==len(ids) and stop[-1]==m['time/.zarray']['shape'][0]
 def col(f,a,b):
  j=step(f);parts=[chunk(f,i)for i in range(a//j,(b-1)//j+1)]
  return np.concatenate(parts)[a%j:a%j+b-a]
 fields=['time','lat','lon','drogue_status']+(['gap']if k=='zalt'else [])
 if k=='zalt':gps=chunk('location_type')
 available={f:set(int(p.name.split('-')[-1])for p in path.glob(f'{k}-{f}-*'))for f in fields}
 groups={}
 for j,id in enumerate(ids):
  a,b=stop[j]-lengths[j],stop[j]
  if not all(set(range(a//step(f),(b-1)//step(f)+1))<=available[f]for f in fields):continue
  v=col('time',a,b)/3600
  ix=(v>=start)&(v<end)
  if not ix.any():continue
  t=v[ix].astype('i8');assert np.all(v[ix]==t) and min(np.diff(t),default=1)>0
  p=np.c_[col('lon',a,b)[ix],col('lat',a,b)[ix]]
  valid=(54<=p[:,0])&(p[:,0]<=59)&(-23<=p[:,1])&(p[:,1]<=-18)
  if not valid.any():continue
  flag=col('drogue_status',a,b)[ix]
  assert np.all(np.isin(flag,[0,1]))
  extra=(gps[j],col('gap',a,b)[ix]) if k=='zalt' else (None,None)
  groups[int(id)]=(t,p,valid,flag,*extra)
 return groups
if __name__=='__main__':
 freeze();verify()
 for k in base:
  g=read(k);print(k,len(g),sum(r[2].sum()for r in g.values()))
  for id,(t,p,v,f,gps,gap)in sorted(g.items()):
   if gap is not None:print(id,v.sum(),gps,np.sum(gap[v]==0),np.unique((t[(gap==0)&v])%6,return_counts=True))
