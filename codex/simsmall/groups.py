from visual import *
from scipy.ndimage import distance_transform_edt
import collections
D=dict(np.load('display.npz'))
L,T,dx,dy,w,h=D['ref1']
def locate(i,j,shift):return L+(j+.5+shift)*dx,T-(i+.5+shift)*dy
def xyoffset(y):
 return g.inv(92,y,92+dx,y)[2],g.inv(92,y,92,y-dy)[2]
def compress(i0,left,right,blank):
 # run endpoints inclusive in original image column indexes, padded with false
 starts=np.where(blank&~np.roll(blank,1,axis=1))
 ends=np.where(blank&~np.roll(blank,-1,axis=1))
 assert (starts[0]==ends[0]).all()
 row=starts[0]
 start=starts[1]-1+left[row];end=ends[1]-1+left[row]
 return np.stack([i0+row,start,end,(start==left[row])|(end==right[row])],1)
def components(runs,first,last,eight):
 prev=[];prevrow=-1;sets=[];lookup={}
 def root(n):
  while sets[n]!=n:
   sets[n]=sets[sets[n]];n=sets[n]
  return n
 cur=[];p=0
 for j,(i,l,r,e)in enumerate(runs):
  sets.append(j)
  if i!=prevrow:
   prev,cur=(cur if i==prevrow+1 else []),[]
   prevrow=i;p=0
  while p<len(prev)and prev[p][1]<l-eight:p+=1
  t=p
  while t<len(prev)and prev[t][0]<=r+eight:
   a,_,b=prev[t]
   sets[root(b)]=root(j);t+=1
  cur.append((l,r,j))
 for j in range(len(runs)):lookup.setdefault(root(j),[]).append(j)
 for ids in lookup.values():
  chunk=runs[ids]
  if chunk[:,3].any()or chunk[0,0]==first or chunk[-1,0]==last:continue
  yield chunk
def tests():
 rng=np.random.default_rng(120635);tot=0;false=0
 for _ in range(4096):
  ext=rng.integers(0,3);m=rng.random((24,24))<.16
  if ext==1:m[:,0]=True
  r,c=rng.uniform(8,15,2)
  x,y=np.meshgrid(np.arange(24),np.arange(24))
  disk=(x-c)**2+(y-r)**2<6**2;m|=disk
  if ext==2:m[:10,10:15]=True
  a=compress(0,np.zeros(24,int),np.full(24,23,int),np.pad(m,((0,0),(1,1))))
  for eight in [0,1]:
   pred=np.zeros_like(m)
   for chunk in components(a,0,23,eight):
    for i,l,h,z in chunk:pred[i,l:h+1]=True
   labels,n=label(m,np.ones((3,3))if eight else None)
   exposed=np.unique(np.r_[labels[[0,-1]].ravel(),labels[:,[0,-1]].ravel(),0])
   expect=(~np.isin(labels,exposed))
   assert np.array_equal(pred,expect)
   if eight:tot+=bool(pred[round(r),round(c)]);false+=bool(ext==2 and pred[round(r),round(c)])
 assert false==0
 print('4096 artificial disks with clutter and edge links, both adjacency rules. Enclosed',tot,'false enclosed among deliberate connections',false)
def make(shift):
 y=locate(np.arange(int(h)),0,shift)[1];ix=np.flatnonzero((y>=-39)&(y<=-33))
 y=y[ix];first=ix[0];last=ix[-1]
 a=np.ceil((contours(y,0,0,'hermite',18240)-L)/dx-.5-shift).astype(int)
 b=np.floor((contours(y,0,0,'hermite',18560)-L)/dx-.5-shift).astype(int)
 assert min(a)>0 and max(b)<w
 runs=[];stats=np.zeros(6,int)
 for i in range(0,len(ix),180):
  rows=ix[i:i+180];start=a[i:i+180];end=b[i:i+180]
  j=np.arange((end-start).max()+3)[None,:]-1
  valid=(j>=0)&(j<=(end-start)[:,None])
  r,c=np.where(valid)
  x0,y0=locate(rows[r],j[0,c]+start[r],shift)
  pos=view(D,x0,y0)
  stats+=np.r_[len(pos),pos.sum(0),pos.any(1).sum()]
  blank=np.zeros_like(valid);blank[r,c]=~pos.any(1)
  runs.append(compress(rows[0],start,end,blank))
 return np.concatenate(runs),first,last,stats
def metrics(chunk,shift):
 i,l,r,_=chunk.T;len0=r-l+1;s=len0.sum()
 ii=i.min();jj=l.min();m=np.zeros((i.max()-ii+3,r.max()-jj+3),bool)
 for u,v,z in zip(i,l,r):
  m[u-ii+1,v-jj+1:z-jj+2]=True
 y=locate((i[0]+i[-1])/2,0,shift)[1]
 ex,ny=xyoffset(y)
 peaks=distance_transform_edt(m,sampling=[ny,ex])
 a,b=np.unravel_index(peaks.argmax(),m.shape)
 x,y=locate(a+ii-1,b+jj-1,shift)
 return dict(x=x,y=y,n=s,area=s*ex*ny/1e6,rpeak=peaks[a,b],ew=m.shape[1]*ex,ns=m.shape[0]*ny)
def scan():
 old,o,gap,z=geometry();rows=[]
 for sh in [0,.5]:
  runs,first,last,stats=make(sh)
  print('grid',sh,'runs',len(runs),'n per layer and union',stats,flush=True)
  for eight in [1,0]:
   group=list(components(runs,first,last,eight))
   m=[metrics(q,sh)for q in group if (q[:,2]-q[:,1]+1).sum()>=25]
   good=[q for q in m if q['area']>=.05 and q['rpeak']>=120]
   print(sh,eight,'interior groups total, n≥25, floor',len(group),len(m),len(good),flush=True)
   counted=0
   for rank,q in enumerate(sorted(good,key=lambda q:(-q['rpeak'],-q['area'])),1):
    x,y=q['x'],q['y'];later=inside(o,x,y);counted+=int(not later)
    rows.append(dict(shift=sh,eight=eight,rank=rank,**q,later=int(later),gap=int(inside(gap,x,y)),us=terms(x,y,0,0,'hermite')[0]-18400))
   print('outside later',counted,flush=True)
 save('components',rows)
if __name__=='__main__':tests();scan()
