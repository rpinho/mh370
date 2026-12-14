import numpy as np,csv
from pathlib import Path
import os,sys,struct,hashlib,zlib,collections,concurrent.futures,subprocess
here=Path.cwd();r=list(csv.DictReader(open('mapped.csv')))
os.chdir(sys.argv[1]);sys.path.insert(0,str(Path.cwd()))
from raster import Raster
from archive import url
from restart import recover
R=[Raster(k,0) for k in range(4)]
ref=np.array([[v.left,v.top,v.dx,v.dy,v.w,v.h]for v in R])
for v,row in zip(R,(here/'raw_hashes.txt').read_text().splitlines()):
 assert hashlib.sha256(v.data).hexdigest()==row.split()[0]
ll=np.array([[float(a['lon']),float(a['lat'])]for a in r])
ids=[j for j,a in enumerate(r)if a['display']=='1']
assert len(ids)==370
want=set(map(int,(here/'edge_ids.txt').read_text().split())) if (here/'edge_ids.txt').exists()else {327}
need=[]
for k,v in enumerate(R):
 keys=set()
 for j in ids:
  x,y=v.xy(*ll[j])
  if not 0<=x<v.w or not 0<=y<v.h:continue
  pad=270 if j in want else 2
  for a in range(max(0,x-pad)//512,min(x+pad,v.w-1)//512+1):
   for b in range(max(0,y-pad)//512,min(y+pad,v.h-1)//512+1):keys.add(b*v.cols+a)
 need.append(sorted(keys))
print('need',list(map(len,need)))
assert len(need[3])==0
unique=[]
for v in R[:2]:
 counts=collections.Counter(map(int,v.p[325]))
 unique.append({int(n):int(a)for n,a in zip(v.p[325],v.p[324])if counts[n]==1})
def read(arg):
 k,a,n,src=arg
 f=src/f'{a}-{a+n}'
 if not f.exists():
  assert src==Path('parts')
  subprocess.run(['curl','--retry','3','--max-time','90','-fsSL','--max-filesize',str(n),'--range',f'{a}-{a+n-1}',url,'-o',str(f)+'.tmp'],check=True)
  Path(str(f)+'.tmp').rename(f)
 buf=f.read_bytes();assert len(buf)==n
 raw=recover(buf) if k else recover(recover(buf))
 m=unique[k];c=collections.Counter();p=65536
 while (p:=raw.find(b'\x78',p))!=-1:
  size=struct.unpack_from('<I',raw,p-4)[0]
  if size in m:c[m[size]-p]+=1
  p+=1
 off,votes=c.most_common(1)[0]
 assert votes>=8 and sum(x>1 for x in c.values())==1,(k,a,off,votes)
 out={}
 for j in need[k]:
  i=int(R[k].p[324][j])-off;s=int(R[k].p[325][j])
  if not 65536<i<i+s+4<len(raw):continue
  assert struct.unpack_from('<I',raw,i-4)[0]==s and raw[i+s-4:i+s]==raw[i+s:i+s+4]
  assert len(zlib.decompress(raw[i:i+s]))==512**2
  out[k,j]=raw[i-4:i+s+4]
 print('range',k,a,n,'raw',off,len(raw),'hits',len(out),flush=True)
 return out,hashlib.sha256(buf).hexdigest()+'  parts/'+f.name
out={};hashes=[];seen=set()
def do(arg):
 try:return read(arg)
 except Exception as exc:print('error',arg,repr(exc),flush=True);return {},None
def batch(lst):
 with concurrent.futures.ThreadPoolExecutor(5)as pool:
  for z,h in pool.map(do,lst):
   if not z:continue
   for key,bb in z.items():
    if key in out:assert out[key]==bb
    out[key]=bb
   hashes.append(h)
def estimate(k,n):
 return int(n+685313372-.00374*(n-2494686628) if k else n-31386389-.029*(n-459386389))
def missing(k):return [int(R[k].p[324][j]) for j in need[k] if (k,j) not in out]
if len(sys.argv)>2:
 todo=[]
 for path in sys.argv[2:]:
  for f in sorted((here/path).resolve().glob('*-*')):
   if not all(v.isdigit() for v in f.name.split("-")):continue
   a,b=map(int,f.name.split('-'));k=int(a>714000000)
   if a<4911000000 and any(a+200000<estimate(k,v)<b-250000 for v in missing(k)):todo.append((k,a,b-a,f.parent))
 batch(todo)
else:
 saved=(here/'ranges.txt').read_bytes()
 batch([(int(a>714000000),a,b-a,Path('parts'))for a,b in [map(int,p.split('/')[-1].split('-'))for p in (here/'ranges.txt').read_text().splitlines()]])
for passid in range(2):
 todo=[]
 for k in [0,1]:
  end=-1
  for t in sorted(missing(k)):
   if t<end:continue
   length=[7000000,5000000][k]+passid*4000000
   a=estimate(k,t)-length//3
   todo.append((k,a,length,Path('parts')))
   end=t+length//3
 print('plan',len(todo),'ranges',sum(z[2]for z in todo)/1e6,'MB',flush=True)
 if todo:batch(todo)
if len(sys.argv)==2:assert saved==('\n'.join(sorted(set(hashes)))+'\n').encode()
print('remaining',missing(0),missing(1))
assert not missing(0) and not missing(1)
(here/'ranges.txt').write_text('\n'.join(sorted(set(hashes)))+'\n')
product={f't{k}_{j}':np.frombuffer(v,'u1')for (k,j),v in sorted(out.items())}
def decode(k,j):
 b=product[f't{k}_{j}'].tobytes()
 return np.frombuffer(zlib.decompress(b[4:-4]),'u1').reshape(512,512)
new=[]
for j in ids:
 values=[]
 for k,v in enumerate(R[:2]):
  x,y=v.xy(*ll[j])
  values.append(decode(k,(y//512)*v.cols+x//512)[y%512,x%512])
 if not any(values):new.append(j)
print('initial blanks',new,flush=True)
(here/'edge_ids.txt').write_text(' '.join(map(str,new))+'\n')
if not set(new).issubset(want):sys.exit(4)
f=Path('dhj_full.tif').read_bytes()
for j in need[2]:
 v=R[2];a=int(v.p[324][j]);n=int(v.p[325][j])
 bb=f[a-4:a+n+4]
 assert struct.unpack_from('<I',bb)[0]==n and bb[-8:-4]==bb[-4:]
 assert len(zlib.decompress(bb[4:-4]))==512**2*2
 product[f't2_{j}']=np.frombuffer(bb,'u1')
np.savez_compressed(here/'tiles.npz',ref=ref,**product)
