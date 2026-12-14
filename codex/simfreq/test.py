from model import *
from pyproj import Transformer
xyz2=Transformer.from_crs(4979,4978,always_xy=True)
def second(t,x,y,h,u,n,d):
 # direct dot-product BFO using independent WGS84 basis and a two-point finite difference for satellite speed
 lon=np.radians(x);lat=np.radians(y)
 c,s=np.cos,np.sin
 ex=np.c_[-s(lon),c(lon),x*0]
 ey=np.c_[-s(lat)*c(lon),-s(lat)*s(lon),c(lat)]
 ez=np.c_[c(lat)*c(lon),c(lat)*s(lon),s(lat)]
 v=ex*u[:,None]+ey*n[:,None]
 r=np.array(xyz2.transform(x,y,h)).T;r0=np.array(xyz2.transform(x,y,x*0)).T
 sat=SAT(t);ds=(SAT(t+.02)-SAT(t-.02))/.04
 def proj(a,b):return (a*b).sum(-1)/np.sqrt((a*a).sum(-1))
 return (proj(sat-r,v-d[:,None]*ez-ds)-proj(ideal-r0,v))*1646652500/C-proj(sat-perth,ds)*3615152500/C+112
def controls():
 rng=np.random.default_rng(129);N=4096
 h,y,d,u,n=rng.uniform([100,-39,-125,-300,-300],[12000,-25,125,300,300],(N,5)).T
 x=lon(y,h,18400)
 for t in [t0,t1]:
  a=frequency(t,x,y,h,np.hypot(u,n)/K,np.arctan2(u,n)/D,-38,down=d)
  b=second(t,x,y,h,u,n,d)
  assert abs(a-b).max()<1e-5 and abs(a-np.roll(b,1)).min()>1e-5
  print('4096 independently computed Hz, max discrepancy < 1e-5')
 for ep in (6.5,13):
  f=rng.uniform(17,130,N);g=f+rng.uniform(0,6,N)
  a,b=rng.uniform(-ep,ep,(2,N))
  p=182-g-a;q=-2-f-b
  assert match(p,q,ep,True).all() and not match(q,p,ep,True).any() and not match(p,q+80,ep,True).any()
  print('4096 positives, 8192 negatives, chance retained after shuffling offsets',int(match(p,q[rng.permutation(N)],ep,True).sum()))
  m,k=rng.uniform(-260,320,(2,N))
  ref=[]
  for f,g in zip(m,k):
   l=max(17,-2-g-ep);r=min(130,-2-g+ep)
   ref.append(l<=r and l<=182-f+ep and r+6>=182-f-ep)
  assert np.array_equal(match(m,k,ep,True),ref)
  assert not (match(m,k,ep,True)&((m-k<152)|(m-k>210))).any()
def summarize_grid():
 rows=read('rotations.csv')
 assert len(rows)==574
 assert len({tuple(r[q]for q in ('k','y','b0','bias','hot','eps'))for r in rows})==len(rows)
 a=dict(tracks())
 missed=0
 for k in '345':
  data=a[int(k)];T,Q,V=pairs(data,1,.125)
  r=[q for q in rows if q['k']==k]
  for ep in ['13','6.5']:
   for hot in '01':
    z=[q for q in r if q['eps']==ep and q['hot']==hot]
    if z:print(k,ep,hot,len(z),min(float(q['first'])for q in z),max(float(q['last'])for q in z),max(float(q['remaining'])for q in z),len(set(q['y']for q in z)))
  for row in r:
   j=np.searchsorted(T,float(row['first']));q=Q[:,j:j+1];v=V[:,j:j+1]
   y=float(row['y']);h=float(row['example_heading_shift']);b0=float(row['b0'])
   x,u,w,B,F,H=calc(q,v,y,h,b0)
   ep=float(row['eps'])
   assert match(F,H,ep,int(row['hot']),float(row['bias']))[0] and tm(b0,B)[0]<=ep/13
   assert max(abs(float(row[key])-v[0])for key,v in zip(('lon','f','g','b1'),(x,F,H,B)))<1e-5
   f,g=calc(q,v,y,h,18400)[-2:]
   missed+=int((f-g)[0]<152 or (f-g)[0]>210)
 assert missed>0
 print('verified row witnesses',len(rows),'nominal screen lost',missed)
controls();summarize_grid()
