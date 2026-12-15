"""Decode the 20 specific 5 m Deep Tow blocks directly, authenticating positions and bytes."""
from points import *
import struct,zlib,subprocess
from restart import recover
from archive import url
def locate(raw,r,b):
 size=r.p[325].astype('int64');a=r.p[324].astype('int64')
 token=struct.pack('<I',size[b])+b'\x78'
 candidates=[];start=0
 while True:
  pos=raw.find(token,start)
  if pos<0:break
  start=pos+1;off=a[b]-pos-4
  # Require validity of the full central block plus independent matches elsewhere.
  matched=[];stage=None
  for k in range(max(0,b-1000),min(len(a),b+1001)):
   n=size[k];u=a[k]-off
   if n<3000 or u<65536 or u+n+4>len(raw):continue
   if raw[u-4:u]!=struct.pack('<I',n) or raw[u+n-4:u+n]!=raw[u+n:u+n+4]:continue
   try:v=zlib.decompress(raw[u:u+n])
   except zlib.error:continue
   if len(v)!=512**2:continue
   matched.append(k)
   if k==b:stage=np.frombuffer(v,dtype='u1').reshape(512,512)
  if stage is None or len(matched)<5:continue
  # Pattern of sizes at the witnessed relative tile indices must be unique across the entire TIFF.
  other=np.flatnonzero(size==size[b])
  for k in matched:
   other=other[(other+k-b>=0)&(other+k-b<len(a))]
   other=other[size[other+k-b]==size[k]]
  if len(other)==1 and other[0]==b:candidates.append((stage,int(off),len(matched)))
 assert len(candidates)==1,(b,len(candidates))
 return candidates[0]
def fetch(start,n):
 p=Path('parts')/f'{start}-{start+n}';p.parent.mkdir(exist_ok=True)
 if not p.exists():
  data=subprocess.check_output(['curl','-fsSL','--range',f'{start}-{start+n-1}','--max-filesize',str(n),'--max-time','70',url])
  assert len(data)==n
  p.write_bytes(data)
 return p.read_bytes()
def run():
 r=raster(1);a=r.p[324].astype('int64');n=r.p[325].astype('int64')
 delta=np.cumsum(np.where(n<580,n+8,0));rows=[];blocks={}
 for name,x,y in points():
  b=idx(r,x,y)
  # Fixed-size range estimate using previously validated archive slope.
  off=a[b]-delta[b];start=int(off+704230000+.00029*(off-1430000000)-1020000)
  size=2400000
  d=fetch(start,size)
  z,o,m=locate(recover(d),r,b);blocks[name]=z
  rows.append(dict(name=name,start=start,size=size,sha256=hashlib.sha256(d).hexdigest(),block=b,offset=o,markers=m,decoded=hashlib.sha256(z.tobytes()).hexdigest()))
  print(name,start,m,flush=True)
  save('ranges',rows)
 np.savez_compressed('native.npz',**blocks)
if __name__=='__main__':run()
