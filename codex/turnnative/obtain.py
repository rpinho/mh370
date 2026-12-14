from selection import *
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
blank,alt,ids,ll=choose(r,ref)
print('controls',len(set(alt)),collections.Counter(r[j]['auv']for j in alt))
need=[tiles(ids,ll,a)for a in ref[:2]]
aux=next(j for j,row in enumerate(r)if row['auv']=='1')
x,y=R[0].xy(*ll[aux]);need[0].append(y//512*R[0].cols+x//512)
print('need',list(map(len,need)),aux,x,y)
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
   a,b=map(int,f.name.split('-'));k=int(a>714000000)
   if any(a+200000<estimate(k,v)<b-250000 for v in missing(k)):todo.append((k,a,b-a,f.parent))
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
np.savez_compressed(here/'tiles.npz',ref=ref,**product)
