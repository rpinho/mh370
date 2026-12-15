"""Deterministic injections, never used to set detector thresholds."""
from shadow import *
def added(f,c,a,L,contrast):
 z=f.raw.copy()
 i=np.abs(f.Y-c[1])<85
 j=np.abs(f.X-c[0])<85
 x,y=np.meshgrid(f.X[j],f.Y[i])
 # Vectorized pixel footprint integration.
 d=np.stack([x-c[0],y-c[1]],axis=-1)
 shift=np.stack(np.meshgrid(*[((np.arange(16)+.5)/16-.5)*s for s in f.px]),axis=-1).reshape(-1,2)
 dp=d[:,:,None,:]+shift
 u=dp@unit(a);v=dp@unit(a+90)
 p=((u>=-8)&(u<0)&(abs(v)<10)).mean(axis=-1)
 q=((u>=0)&(u<=L)&(abs(v)<10)).mean(axis=-1)
 ix=np.ix_(i,j)
 z[ix]=np.rint(np.clip(z[ix]+(p-q)*contrast*f.s,1,255))
 return z
def run():
 f=Field('DT_FE0086');H=f.meta['FISH_HEIGH'];R=f.meta['RANGE_CONT']
 rows=[];summary=[]
 for h in [1,3,5,10]:
  L=h*R/(H-h)
  for contrast in [0,6,10]:
   res=[]
   for loc,c in comparisons(f):
    for a in [(f.h+90)%360,(f.h-90)%360]:
     z=added(f,c,a,L,contrast)
     g=Group(Field(f.tag,z) if contrast else f,c)
     def accepted(inv):
      # Preserve both centroid tolerances when checking the opposite azimuth.
      return any(norm(g.dark[i].center-c-unit(a)*L/2)<=15 and norm(g.bright[j].center-c+unit(a)*4)<=15 for i,j in g.pairs((a+inv)%360))
     res.append(dict(height=h,span=round(L,3),contrast=contrast,window=loc,bearing=round(a,3),found=int(accepted(0)),opposite=int(accepted(180)),any_pair=int(bool(g.pairs(a)))))
   rows.extend(res)
   summary.append(dict(height=h,span=round(L,3),contrast=contrast,n=len(res),found=sum(r['found'] for r in res),opposite=sum(r['opposite'] for r in res),any_pair=sum(r['any_pair'] for r in res)))
 save('injections',rows);save('recovery',summary)
if __name__=='__main__':run()
