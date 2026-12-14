import csv,sys,json
from acquire import *
import numpy as np
from numcodecs import blosc
sources={'zarr':s3+'latest/gdp-v2.01.zarr/','z6':s3+'experimental/gdp6h_ragged_sep23.zarr/'}
sources['zalt']=s3+'latest/gdp-v2.01.1.zarr/'
def subset():
 r=csv.DictReader(open('raw/6hour.csv'));next(r)
 return set(int(row['ID'])for row in r if '2014-03-08'<=row['time']<'2015-07-30' and -23<=float(row['latitude'])<=-18 and 54<=float(row['longitude'])<=59)
def source(name,download=False):
 urls={name+'.json':sources[name]+'.zmetadata'}
 if download:many(urls)
 meta=json.load(open('raw/'+name+'.json'))['metadata']
 def chunks(f):return meta[f+'/.zarray']['chunks'][0]
 def chunk(f,j):
  key=f'{name}-{f}-{j}'
  urls[key]=sources[name]+f+'/'+str(j)
  return key
 def var(f,j=0):
  key=chunk(f,j)
  if download:fetch((key,urls[key]))
  spec=meta[f+'/.zarray']
  assert spec['compressor']['id']=='blosc'
  return np.frombuffer(blosc.decompress((Path('raw')/key).read_bytes()),dtype=spec['dtype'])
 if name=='zalt':var('location_type')
 ids=var('ID'if name=='zarr'else 'id')
 lengths=var('rowsize')
 assert len(set(ids))==len(ids) and lengths.sum()==meta['time/.zarray']['shape'][0]
 stops=lengths.cumsum(); included={}
 for i,id in enumerate(ids):
  if id in subset_ids:included[int(id)]=(int(stops[i]-lengths[i]),int(stops[i]))
 print(name,'present',sorted(included),'absent',sorted(subset_ids-set(included)),flush=True)
 fields=['lat','lon','time','drogue_status']+(['ids','gap'] if name=='zarr' else ['gap'] if name=='zalt' else [])
 def chunkids(a,b,f):return range(a//chunks(f),(b-1)//chunks(f)+1)
 for a,b in included.values():
  for f in fields:
   for j in chunkids(a,b,f):chunk(f,j)
 if download:many(urls)
 def arr(a,b,f):
  i=a%chunks(f)
  return np.concatenate([var(f,j) for j in chunkids(a,b,f)])[i:i+b-a]
 return {id:{f:arr(a,b,f)for f in fields}for id,(a,b)in included.items()},urls
subset_ids=subset()
if __name__=='__main__':
 for name in sources:
  q,u=source(name,download='--download'in sys.argv)
  print(name,len(q),len(u))
