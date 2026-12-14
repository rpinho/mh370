from links import *
from tight import split,score
from project import subset
def run():
 out=[];reference={int(float(q['case'])):float(q['reference_s'])for q in read('clock')}
 for ep in ['hermite','linear']:
  k,m,T,V,Q=cells(ep);aligned=np.array([reference[int(j)]for j in k])
  for n,x,y in candidates():
   b,ok=necessary((x,y),ep,2000)
   for clock in [True,False]:
    if not clock and n not in ['C3','C10','C11']:continue
    near=((aligned+60>=T[:,0])&(aligned-60<=T[:,2]))if clock else True
    sub=subset(cells(ep),near&ok&(b.max(1)<=1))
    for step in [10,6,3,2,1,.5,.25]:
     if not len(sub[0]):break
     sel=[]
     for i in range(0,len(sub[0]),36):
      L,U,F,G=score((x,y),ep,subset(sub,slice(i,i+36)),2000,0,step,0,1,True)
      B=np.maximum(margins(L),-margins(U)).max((-1,-2))
      sel.append(np.maximum(B-1,freq(F,G)).min(-1))
     v=np.concatenate(sel);keep=v<=0
     if sum(keep)>500:break
     if not keep.any():sub=subset(sub,keep);break
     if step==.25:sub=subset(sub,keep);break
     sub=split(subset(sub,keep))
    count=len(sub[0]);group=' '.join(map(str,np.unique(sub[0])))
    out.append(dict(ep=ep,n=n,clock=clock,count=count,remaining=group,first=sub[2].min()if count else -1,last=sub[2].max()if count else -1))
    print(ep,n,clock,count,group,flush=True)
 save('angular',out)
if __name__=='__main__':run()
