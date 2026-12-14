from method import *
def run():
 meta,B,i,j=load();l,t,dx,dy=meta
 ang=np.radians([55.5563,145.5563])
 A=np.stack([np.sin(ang),np.cos(ang)],1)
 count=zero=0;shape=[]
 for start in range(0,len(B),64):
  r,c=np.where(np.ones_like(B[start:start+64],bool))
  pts=np.stack(T.transform(l+(c+j+.5)*dx,t-(r+i+start+.5)*dy),-1)-origin
  u,v=(pts@A.T).T
  keep=(abs(u)<=20000)&(abs(v)<=17000)
  a=B[r[keep]+start,c[keep]]
  if len(a):assert a.min()>=0
  count+=len(a);zero+=sum((a==0).astype(np.int64))
  if (a==0).any():
   sel=keep&(B[r+start,c]==0)
   shape.append(np.stack([u[sel],v[sel]],1))
 q=np.vstack(shape)
 print('all native',count,'zero',zero,'range',q.min(0).round(2),q.max(0).round(2))
 assert zero==34228
if __name__=='__main__':run()
