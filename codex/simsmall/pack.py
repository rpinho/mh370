from raw import *
import zlib,subprocess
from concurrent.futures import ThreadPoolExecutor
def fetch(k,start,length):
 f=Path('parts')/f'{start}-{start+length}'
 for alt in ['../../north/parts','../../simmap/raw/parts']:
  if not f.exists():f=Path(alt)/f.name
 if not f.exists():
  f=Path('parts')/f.name
  subprocess.run(['curl','-fsSL','--range',f'{start}-{start+length-1}','--retry','2','--max-time','150','--max-filesize',str(length),url,'-o',str(f)+'.tmp'],check=True)
  Path(str(f)+'.tmp').rename(f)
 assert f.stat().st_size==length
 off,raw,votes=recover_range(k,f)
 r=rasters[k];out={}
 for j in extent(k):
  p=int(r.p[324][j])-off;s=int(r.p[325][j])
  if not 65536<p<p+s+4<len(raw):continue
  assert struct.unpack_from('<I',raw,p-4)[0]==s and raw[p+s-4:p+s]==raw[p+s:p+s+4]
  assert len(zlib.decompress(raw[p:p+s]))==r.dtype.itemsize*512*512
  out['t%d_%d'%(k,j)]=raw[p-4:p+s+4]
 return [f.name,hashlib.sha256(f.read_bytes()).hexdigest(),k,votes,off,len(raw),len(out)],out
req=[(0,183000000,12000000),(0,204000000,18000000),(1,1700000000,17000000),(1,1726459444,11000000),(1,1729459444,21000000),(2,4944292468,20000000),(3,5355000000,11000000),(3,5450000000,18000000),(3,5475000000,17000000),(3,5515000000,15000000),(3,5596700000,23000000),(3,5631699403,26000000)]
out={};log=[];overlap=0
for src in ['aisinterior','aisdisplay','simmap']:
 base=Path('../../'+src+'/src/tiles.npz')
 z=np.load(base)
 for k in range(4):
  for j in extent(k):
   key='t%d_%d'%(k,j)
   if key in z.files:out[key]=z[key].tobytes()
 print('prior raw payloads',src,len(out))
with ThreadPoolExecutor(3)as pool:
 for row,product in pool.map(lambda v:fetch(*v),req):
  print(row,flush=True);log.append(row)
  for key,b in product.items():
   if key in out:assert b==out[key];overlap+=1
   out[key]=b
print('overlap',overlap)
ref=np.array([[r.left,r.top,r.dx,r.dy,r.w,r.h,r.cols,r.dtype.itemsize]for r in rasters])
for k in range(4):
 q=set('t%d_%d'%(k,j)for j in extent(k));missing=q-set(out)
 print('missing',k,len(missing))
 print(missing)
 assert not missing
np.savez_compressed(here/'tiles.npz',ref=ref,**{key:np.frombuffer(b,'u1')for key,b in sorted(out.items())})
with open(here/'ranges.csv','w')as f:
 w=csv.writer(f);w.writerow(['span','sha256','k','matches','offset','length','tiles']);w.writerows(log)
