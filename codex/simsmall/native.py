from links import *
import zlib,struct
from functools import lru_cache
@lru_cache(None)
def load():
 z=np.load('tiles.npz');R=[]
 for k,(L,T,dx,dy,w,h,cols,sz) in enumerate(z['ref']):
  keys=[q for q in z.files if q.startswith(f't{k}_')]
  blocks={}
  for key in keys:
   data=z[key].tobytes();n=struct.unpack_from('<I',data)[0]
   assert n+8==len(data) and data[-8:-4]==data[-4:]
   block=np.frombuffer(zlib.decompress(data[4:-4]),dtype=('<u2'if sz==2 else 'u1')).reshape(512,512)
   if k in(2,3):block=((block>0)&(block!=256)).astype('u1')
   blocks[divmod(int(key.split('_')[1]),int(cols))]=block
  R.append((L,T,dx,dy,int(w),int(h),blocks))
 return R
def get(x,y,radius):
 patches=[]
 for k,(L,T,dx,dy,w,h,tiles) in enumerate(load()):
  a,b=max(0,int((x-L-radius/84000)/dx)),min(w-1,int((x-L+radius/84000)/dx))
  c,d=max(0,int((T-y-radius/109000)/dy)),min(h-1,int((T-y+radius/109000)/dy))
  if b<a or d<c:patches.append(None);continue
  j0,j1=a//512,b//512;i0,i1=c//512,d//512
  patch=np.vstack([np.hstack([tiles[(i,j)]for j in range(j0,j1+1)])for i in range(i0,i1+1)])
  patches.append((L+j0*512*dx,T-i0*512*dy,dx,dy,patch))
 return patches
def check(n,x,y,radius,controls=True):
 patches=get(x,y,radius)
 layers=[]
 off=[]
 for patch in patches:
  if patch is None:layers.append(99999.);off.append(99999.);continue
  L,T,dx,dy,z=patch
  i,j=np.nonzero(z)
  px=L+(j+.5)*dx;py=T-(i+.5)*dy
  d2=((px-x)*83000)**2+((py-y)*109000)**2
  m=d2<radius**2
  if m.any():
   d=g.inv(*np.broadcast_arrays(x,y,px[m],py[m]))[2]
   layers.append(d.min())
   off.append(min(g.inv(*np.broadcast_arrays(x,y,px[m]+dx/2,py[m]-dy/2))[2].min(),g.inv(*np.broadcast_arrays(x,y,px[m]-dx/2,py[m]+dy/2))[2].min()))
  else:layers.append(99999.);off.append(99999.)
 a=np.arange(-radius,radius+1,5.);m=len(a)//2
 X,Y=np.meshgrid(a,a)
 tr=Transformer.from_crs(f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',4326,always_xy=True)
 u,v=tr.transform(X,Y)
 stack=[]
 for p in patches:
  if p is None:stack.append(np.zeros_like(u,bool));continue
  L,T,dx,dy,z=p
  i=np.floor((T-v)/dy).astype(int);j=np.floor((u-L)/dx).astype(int)
  inside=(i>=0)&(j>=0)&(i<z.shape[0])&(j<z.shape[1])
  values=np.zeros_like(u,bool);values[inside]=z[i[inside],j[inside]]>0
  stack.append(values)
 hit=np.stack(stack,-1);pos=hit.any(-1)
 group=[]
 for eight in [1,0]:
  c,count=label(~pos,np.ones((3,3))if eight else None)
  mask=c==c[m,m] if not pos[m,m]else np.zeros_like(pos)
  d=distance_transform_edt(~pos)*5
  border=mask[[0,-1]].any()or mask[:,[0,-1]].any()
  peak=(d*mask).max()
  j,k=np.unravel_index((d*mask).argmax(),d.shape)
  group.append((mask.sum()*25/1e6,border,peak,u[j,k],v[j,k]))
 area,border,peak,px,py=group[0]
 row=dict(site=n,x=x,y=y,nearest=min(layers),corner=min(off),auv=layers[0],dt=layers[1],dh=layers[2],gp=layers[3],area=area if not border else -1,open=int(border),peak=peak if not border else -1,px=px if not border else -1,py=py if not border else -1,area4=group[1][0] if not group[1][1] else -1,open4=int(group[1][1]))
 print(n,np.round(layers,1),np.round([area,border,peak,group[1][0],group[1][1]],5),flush=True)
 if controls:
  # Random placements. Use ring-independent 5 m cell centers trimmed by 200 m, uniform in local square
  rng=np.random.default_rng(86190+int(n[1:]))
  i,j=rng.integers(40,len(a)-40,(2,4096))
  ox,oy=u[i,j],v[i,j]
  display=view(D,ox,oy).any(1)
  da=distance_transform_edt(~pos)[i,j]*5
  # exact all-product centers for 120m clearance for overview
  valid=np.ones(len(i),bool)
  U,V=np.meshgrid(np.arange(-5,6),np.arange(-5,6))
  for k in range(4):
   l,t,ddx,ddy,w,h=D['ref'+str(k)]
   jj=np.floor((ox-l)/ddx).astype(int)[:,None]+U.ravel()
   ii=np.floor((t-oy)/ddy).astype(int)[:,None]+V.ravel()
   ok=(jj>=0)&(ii>=0)&(jj<w)&(ii<h)
   present=np.zeros_like(ok)
   present[ok]=((D['mask'+str(k)][ii[ok],jj[ok]//8]>>(7-jj[ok]%8))&1)>0
   I,J=np.where(present)
   dd=g.inv(ox[I],oy[I],l+(jj[I,J]+.5)*ddx,t-(ii[I,J]+.5)*ddy)[2]
   valid[I[dd<120]]=False
  row.update(overview_blank=sum(~display),blank_filled=sum((~display)&pos[i,j]),overview_pos=sum(display),pos_lost=sum(display&~pos[i,j]),disk120=sum(valid),disk120_fail=sum(valid&(da<120)),disk120_hard_fail=sum(valid&(da<110)),disk120_missed=sum(~valid&(da>=120)),disk120_true=sum(da>=120))
 return row
def run():
 out=[]
 for n,x,y in candidates():
  out.append(check(n,x,y,1500 if n in ['C3','C5','C6','C8']else 750))
 save('native',out)
if __name__=='__main__':run()
