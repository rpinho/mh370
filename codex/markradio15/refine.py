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
def test():
 b=cells('hermite');k,m,T,V,Q=b
 a,c,d,h,j=split(b)
 assert np.allclose((V[:,:,0]+2*V[:,:,1]+V[:,:,2])/4,h[:len(T),:,-1])
 assert np.allclose((Q[:,:,0]+3*Q[:,:,1]+3*Q[:,:,2]+Q[:,:,3])/8,j[len(T):,:,0])
 print('joint cubic and quadratic split',len(T))
