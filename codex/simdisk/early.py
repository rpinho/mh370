from clocktest import *
from tight import score,split
from project import subset
def test():
 for ep in ['hermite','linear']:
  k,m,T,V,Q=cells(ep)
  for offset in [0,-500,500]:
   for scale in [1,2]:
    bm,ok=necessary(P,ep,2000,0,offset)
    early=ok&(bm.max(-1)<=scale)&(T[:,0]<400)
    b=subset(cells(ep),early)
    for step in [10,6,3,2,1,.5,.25]:
     if not len(b[0]):break
     sel=[]
     for k0 in range(0,len(b[0]),32):
      part=subset(b,slice(k0,k0+32))
      L,U,F,G=score(P,ep,part,2000,offset,step,0,scale,True)
      B=np.maximum(margins(L),-margins(U)).max((-1,-2))
      sel.append(np.maximum(B-scale,freq(F,G)).min(-1))
     z=np.concatenate(sel)
     msk=z<=0
     print(ep,offset,scale,step,'min',round(z.min(),3),'n',sum(msk),'intervals',[(j,round(float(times.min()),3),round(float(times.max()),3))for j in np.unique(b[0][msk])if len(times:=b[2][msk&(b[0]==j)])],flush=True)
     if not msk.any() or sum(msk)>300:break
     b=split(subset(b,msk))
    assert not msk.any(), "Early paired phase found"
if __name__=='__main__':test()
