import numpy as np
def bed(z,x,y):
 i=np.floor(x).astype(int);j=np.floor(y).astype(int)
 assert i.min()>=0 and j.min()>=0 and i.max()+1<z.shape[1] and j.max()+1<z.shape[0]
 fx=x-i;fy=y-j
 return (1-fy)*((1-fx)*z[j,i]+fx*z[j,i+1])+fy*((1-fx)*z[j+1,i]+fx*z[j+1,i+1])
def horizon(z,x,y,u,v,target=0):
 # On each bilinear patch z(t)=A+B*t+C*t^2. The height required above
 # the vehicle's bed is max((z(t)-z(0))/t)+z(0)-z(1).
 x,y,u,v=np.broadcast_arrays(x,y,u,v)
 dx=u-x;dy=v-y
 def cuts(x,d):
  k=np.arange(1,int(np.ceil(abs(d).max()))+2)
  q=(np.floor(x)[:,None]+np.where(d[:,None]>=0,k,1-k)-x[:,None])/np.where(d==0,1,d)[:,None]
  return np.where((d[:,None]!=0)&(q>0)&(q<1),q,1.)
 t=np.sort(np.column_stack([np.zeros_like(x),cuts(x,dx),cuts(y,dy),np.ones_like(x)]))
 a,b=t[:,:-1],t[:,1:];mid=(a+b)/2
 sx=dx[:,None];sy=dy[:,None]
 i=np.floor(x[:,None]+mid*sx).astype(int);j=np.floor(y[:,None]+mid*sy).astype(int)
 assert i.min()>=0 and j.min()>=0 and i.max()+1<z.shape[1] and j.max()+1<z.shape[0]
 X=x[:,None]-i;Y=y[:,None]-j;p=z[j,i];q=z[j,i+1]-p;r=z[j+1,i]-p;s=z[j+1,i+1]-p-q-r
 z0=bed(z,x,y)
 A=np.where(a==0,0,p+q*X+r*Y+s*X*Y-z0[:,None])
 A=A-target
 B=q*sx+r*sy+s*(X*sy+Y*sx);C=s*sx*sy
 def value(l):return np.where((l==0)&(target>0),-np.inf,A/np.where(l>0,l,1)+B+C*l)
 turning=np.sqrt(np.maximum(0,A/np.where(C!=0,C,1)))
 m=np.maximum(value(a),value(b))
 m=np.where((C<0)&(turning>a)&(turning<b),np.maximum(m,value(turning)),m)
 return np.maximum(0,np.max(np.where(b>a,m,-np.inf),axis=1)+z0+target-bed(z,u,v))
