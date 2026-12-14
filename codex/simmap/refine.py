from project import *
def split(base):
 k,m,T,V,Q=base
 def halves(q):
  a=[q[:,:,0]];b=[q[:,:,-1]]
  while q.shape[2]>1:
   q=(q[:,:,1:]+q[:,:,:-1])/2
   a.append(q[:,:,0]);b.append(q[:,:,-1])
  return np.concatenate([np.stack(a,2),np.stack(b[::-1],2)])
 t=np.concatenate([T[:,:2],T[:,1:]],0)
 return np.tile(k,2),np.tile(m,2),np.stack([t[:,0],t.mean(1),t[:,1]],1),halves(V),halves(Q)
def improve(ep,pos,base,tail,shift,cal):
 bm,ok=necessary(pos,ep,tail,0,shift,base=base)
 base=subset(base,ok&(bm[:,cal]<=1))
 if len(base[0])==0:return 999,0,0,0
 t=0
 for depth,step in enumerate([6,3,2,1,.5,.25,.125]):
  a=np.array(orientations(step)).reshape(2,-1)
  out=[];low=np.inf
  for j in range(0,len(base[0]),32):
   L,U,h,o=orientation_intervals(pos,ep,subset(base,slice(j,j+32)),step,tail,shift)
   l,r=timing(L,U)
   bound=np.where(h<=0,np.maximum(l[...,cal],-r[...,cal]),999)
   low=min(low,bound.min())
   out.append((bound<=0).any(0))
  t=len(base[0]);ids=np.concatenate(out)
  if not ids.any() or depth==6:return low,sum(ids),t,step
  base=split(subset(base,ids))
def test():
 b=cells('hermite');k,m,T,V,Q=b
 a,c,d,h,j=split(b)
 assert np.allclose((V[:,:,0]+2*V[:,:,1]+V[:,:,2])/4,h[:len(T),:,-1])
 assert np.allclose((Q[:,:,0]+3*Q[:,:,1]+3*Q[:,:,2]+Q[:,:,3])/8,j[len(T):,:,0])
 print('joint cubic and quadratic split',len(T))
def run():
 for ep in ['hermite','linear']:
  base=cells(ep)
  for n,g,x,y in sites():
   if n not in ['N11838','N7166','B']:continue
   for shift in [0,-500,500]:
    print(ep,n,shift,*improve(ep,(x,y),base,2000,shift,0),flush=True)
if __name__=='__main__':test();run()
