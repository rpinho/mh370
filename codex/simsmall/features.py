import numpy as np
def view(image,x,y):
 flags=[]
 for k in range(4):
  L,T,dx,dy,w,h=image['ref'+str(k)]
  j=np.floor((x-L)/dx).astype(int);i=np.floor((T-y)/dy).astype(int)
  m=(i>=0)&(j>=0)&(i<h)&(j<w)
  ok=np.zeros(len(i),bool)
  ok[m]=((image['mask'+str(k)][i[m],j[m]//8]>>(7-j[m]%8))&1)>0
  flags.append(ok)
 return np.stack(flags,1)
