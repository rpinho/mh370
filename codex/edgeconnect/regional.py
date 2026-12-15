from tags import *
from pyproj import Transformer
import zlib,hashlib
# south/east exceed both extents with 1 empty cell around bounds
for F in (5,3,1):
 S=150*F
 X0=8835300-S;Y0=-1065000+S
 # back left 9457622, width 1908840, bottom -4916091.5, lies inside depth rectangle
 shape=(27443//F+3,27012//F+3)
 out=np.zeros(shape,bool)
 for n,src,h in [('depth','../../records/grid','247f4be9f1044eb1ca9305369fc117be9ab9f375632f2772c3af788c1794094e'),('back','../../turnsurvey/raw/grid0','2487be579a739843055963af7ba5b4ca1b315203e0817d8e185d367ba9150da4')]:
  t=next(pages(src));d=Path(src+'.tif').read_bytes()
  assert hashlib.sha256(d).hexdigest()==h
  L,T=t[33922][3:5];step=t[33550][0];W=int(t[256][0]);H=int(t[257][0])
  assert L>=X0+S and T<=Y0-S and L+step*W<=X0+(shape[1]-1)*S and T-step*H>=Y0-(shape[0]-1)*S
  nx=(W+511)//512
  NODATA=np.float32(float(bytes(t[42113]).strip(b'\x00')))
  def lookup(x):return (x//S).astype('i')
  ix=np.arange(W)*step+L-X0;iy=np.arange(H)*step+Y0-T
  il,ir=lookup(ix),lookup(ix+step-0.0001)
  jt,jb=lookup(iy),lookup(iy+step-0.0001)
  assert np.all(ir-il<=1)and np.all(jb-jt<=1)
  for k in range(len(t[324])):
   j,i=divmod(k,nx)
   start,size=int(t[324][k]),int(t[325][k])
   v=np.frombuffer(zlib.decompress(d[start:start+size]),dtype='<f4').reshape(512,512)[:H-512*j,:W-512*i]
   ok=np.isfinite(v)&(v!=NODATA)
   if not ok.any():continue
   r,c=np.where(ok);r+=j*512;c+=i*512
   out[jt[r],il[c]]=1
   if n=='back':
    out[jb[r],il[c]]=1;out[jt[r],ir[c]]=1;out[jb[r],ir[c]]=1
  print(F,n,int(out.sum()))
  del t,d
 p=np.load('depth.npz')['p'];x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(*p.T)
 I=lookup(x-X0);J=lookup(Y0-y)
 print(I,J,out[J,I])
 np.savez_compressed('global%d.npz'%F,ok=np.packbits(out,axis=1),cols=shape[1],i=I,j=J,X=X0,Y=Y0,s=S)
 if F==5:break
