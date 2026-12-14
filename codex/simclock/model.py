from first import *
from scipy.spatial import cKDTree
from scipy.optimize import least_squares
# representative RGBs
palette=np.array([[125,25,111],[56,208,64],[28,81,185],[250,250,250],[108,161,211],[239,188,244],[122,229,239],[177,226,85],[235,232,99],[188,93,49]],float)
def pixels(pal=palette,limit=78.):
 flat=rgb.reshape(-1,3)
 # Pixels above background and with sufficient color contrast
 ok=(flat.max(1)>94)&((np.ptp(flat,axis=1)>42)|(flat.min(1)>150))
 j=np.where(ok)[0]
 ds,i=cKDTree(pal).query(flat[ok])
 return [np.column_stack((a%rgb.shape[1],a//rgb.shape[1]))for a in [j[(i==k)&(ds<=limit)]for k in range(len(pal))]]
def pts(a,c):
 x,y,scale,theta=c[:4]
 u,v=a.T
 h=np.cos(theta);s=np.sin(theta)
 return np.column_stack([x+scale*(h*u-s*v),y+scale*(s*u+h*v)])
def opt(a,p,b):
 aa=a-a[-1];p=p[p[:,1]<741];tree=cKDTree(p)
 def error(c):
  q=pts(aa,c)
  d,j=tree.query(q)
  return np.clip(np.minimum(d,np.maximum(q[:,1]+30,0)),0,95)
 def error2(c):
  q=pts(aa,c)
  return np.minimum(100,cKDTree(q).query(p)[0])
 res=[]
 for sc in [16.8,18.8]:
  c=[*b,sc,0]
  for f in [error2,error,error2,error]:
   c=least_squares(f,c,loss='soft_l1',f_scale=12,max_nfev=40).x
  res.append((sum(error2(c))/len(p)+sum(error(c))/len(a),c))
 return min(res,key=lambda r:r[0])[1]
if __name__=='__main__':
 solutions=[]
 for i,(a,p,b)in enumerate(zip(X,pixels(),ends)):
  c=opt(a,p,b)
  w=pts(a-a[-1],c)
  dist=cKDTree(p).query(w)[0]
  j=np.where(w[:,1]>10)[0];diff=np.linalg.norm(w-A,axis=1)
  print(i+1,len(p),*np.round(c,4),'median,p90',np.quantile(dist[j],[.5,.9]).round(2),'nearest',min(diff).round(1),np.argmin(diff),'t visible',j[0],flush=True)
  solutions.append(c)
 np.savetxt('init.csv',solutions,fmt='%.7f',delimiter=',')
