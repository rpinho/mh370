from source2 import *
from compare import start,end
def scan(download=False):
 name='zarr';root=sources[name]
 urls={name+'.json':root+'.zmetadata'}
 meta=json.load(open('raw/'+name+'.json'))['metadata']
 def key(f,j):return f'{name}-{f}-{j}'
 def ensure(f,js):
  src={key(f,j):root+f+'/'+str(j)for j in js};urls.update(src)
  if download:many(src)
 def var(f,j=0):
  z=meta[f+'/.zarray'];step=z['chunks'][0]
  return np.frombuffer(blosc.decompress((Path('raw')/key(f,j)).read_bytes()),dtype=z['dtype'])[:z['shape'][0]-step*j]
 for f in ['ID','rowsize','location_type']:ensure(f,[0])
 ids=var('ID');length=var('rowsize')
 sz=length.cumsum();n=meta['time/.zarray']['shape'][0];assert sz[-1]==n
 step=meta['time/.zarray']['chunks'][0]
 assert all(meta[f+'/.zarray']['chunks']==[step]for f in ['time','lat','lon'])
 js=range((n+step-1)//step)
 ensure('time',js)
 bytime={}
 for j in js:
  t=var('time',j)/3600
  ix=np.flatnonzero((t>=start)&(t<end))
  if len(ix):bytime[j]=ix
 print('Relevant times',sum(map(len,bytime.values())),len(bytime),flush=True)
 ensure('lat',bytime)
 bylat={}
 for j,ix in bytime.items():
  y=var('lat',j)[ix];ii=ix[(y>=-23)&(y<=-18)]
  if len(ii):bylat[j]=ii
 print('Relevant latitudes',sum(map(len,bylat.values())),len(bylat),flush=True)
 ensure('lon',bylat)
 result=set()
 for j,ix in bylat.items():
  x=var('lon',j)[ix];ii=ix[(x>=54)&(x<=59)]
  for i in ii:result.add((int(ids[np.searchsorted(sz,j*step+i,side='right')]),int(j*step+i)))
 valid_ids=set(i for i,k in result)
 print('All GDP hourly',len(result),sorted(valid_ids),'extra',sorted(valid_ids-subset_ids),flush=True)
 return valid_ids,urls,len(result)
if __name__=='__main__':scan('--download'in sys.argv)
