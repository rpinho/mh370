"""Only public GA archive ranges identified using tile offsets and compressed lengths."""
from design import *
from source import get,recover,identify
import zlib,struct
rows={94,95,99,100,102,103,*range(106,112),*range(114,120),*range(121,125),127,128,130,131}
available=[(1,x,sz) for x,sz in [(1794,22),(1855,15),(1963,16),(2004,15),(2022,27),(2134,18)]]+[(0,x,sz) for x,sz in [(243,6),(247,12),(273,6),(277,10),(307,9),(323,6),(327,10)]]
more=[(1,1824,19),(1,1887,29),(1,1914,30),(1,1978,28),(1,2050,22),(1,2100,23),(0,260,15),(0,286,22),(0,313,13),(0,336,17)]
assert sum(t for _,_,t in more)<=250
def targets():
 meta=np.loadtxt('metadata.csv',delimiter=',',skiprows=1)
 return sorted(int(b) for b,x,y,k,*_ in meta if int(k) in rows)
def tiles(i):
 r=raster(1);au=raster(0)
 if i==1:return targets()
 out=set()
 for b in targets():
  x,y=xy(r,b)
  j,k=au.xy(x,y)
  for u in range((j-430)//512,(j+430)//512+1):
   for v in range((k-430)//512,(k+430)//512+1):
    bid=u+v*au.cols
    if 0<=bid<len(au.p[325]):out.add(bid)
 return sorted(out)
def tile(i,b):
 return Path(f'tiles/{i}_{b}.npy')
def decode(i,x,sz):
 part=get(x*10**6,sz*10**6)
 raw=recover(part) if i==1 else recover(recover(part))
 r=raster(i)
 off,votes=identify(r,raw)
 count=0
 Path('tiles').mkdir(exist_ok=True)
 for j in tiles(i):
  a,n=int(r.p[324][j])-off,int(r.p[325][j])
  if a<65536 or a+n+4>=len(raw):continue
  assert struct.unpack_from('<I',raw,a-4)[0]==n
  assert raw[a+n:a+n+4]==raw[a+n-4:a+n]
  block=np.frombuffer(zlib.decompress(raw[a:a+n]),dtype=r.dtype).reshape(512,512)
  path=tile(i,j)
  if path.exists():assert np.array_equal(block,np.load(path))
  else:np.save(path,block)
  count+=1
 print(i,x,sz,'offset',off,'votes',votes,'blocks',count,flush=True)
 return [i,x,sz,hashlib.sha256(part).hexdigest(),off,len(raw),votes,count]
if __name__=='__main__':
 data=available if 'local' in sys.argv else more
 for args in data:
  try:row=decode(*args)
  except Exception as e:
   print('error',args,str(e)[:140],flush=True)
   if 'Could not resolve' in str(e) or 'exit status 6' in str(e):raise
   continue
  with open('ranges.csv','a') as f:csv.writer(f).writerow(row)
