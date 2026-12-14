from align import *
from scipy.optimize import least_squares
import csv,json
forbidden2=forbidden|((yy>66)&(yy>585-xx)&(yy<845-xx)&(xx<665))
train2=train&~ndi.binary_dilation(forbidden2,iterations=10)
test2=test&~ndi.binary_dilation(forbidden2,iterations=10)
def terrain2(src,m,kind):
 # exact coordinates, calculate direction derivative in image
 p=tran(reg(reverse(m),np.dstack([xx,yy])),kind,True)
 q=((p-[78,-20])*[60,-60]).astype('f4')
 z=cv2.remap(src,q,None,cv2.INTER_LINEAR)
 dy,dx=np.gradient(ndi.gaussian_filter(z,.8))
 return norm(dy-dx).astype('f4')
def estimate(src,kind,A):
 m=first(kind)
 for step,(w,r,th,tol) in enumerate([(21,48,.42,7),(21,20,.43,4),(17,11,.45,3),(17,8,.42,2.5)]):
  b=terrain2(src,m,kind)
  t=cor(A,b,train2,w,r,23)
  use=t[:,4]>th
  p=t[use,:2]+t[use,2:4];aim=t[use,:2]
  m2,f=cv2.estimateAffine2D(p,aim,ransacReprojThreshold=tol,maxIters=50000,confidence=.999)
  f=f[:,0]>0
  stepmat=fit(p[f],aim[f])
  m=np.c_[m,[0,0,1]]@stepmat
  print(kind,step,sum(use),sum(f),np.round(np.median(t[:,5]),4),np.round(m.ravel(),4),flush=True)
 return m
def details(src,kind,A,m,part=test2):
 b=terrain2(src,m,kind)
 t=cor(A,b,part,16,10,20)
 use=t[:,4]>=.38
 print('detail',kind,len(t),sum(use),'med centre / rolled',np.round(np.median(t[:,4:],0),4),'shift quantiles',np.round(np.quantile(np.linalg.norm(t[use,2:4],axis=1),[.5,.9,.95]),2))
 return t
def run():
 A=norm(img.mean(2)).astype('f4')
 out={};rows=[]
 for source in ['eto','gmt']:
  src=np.load('base.npz')[source]
  for kind in ['32746','32747','32748','3857','eq']:
   m=estimate(src,kind,A)
   t=details(src,kind,A,m)
   out[source+kind]=m.tolist()
   rows.extend([[source,kind,*row]for row in t])
 with open('check.csv','w')as fp:csv.writer(fp,lineterminator='\n').writerows(rows)
 json.dump(out,open('fits.json','w'),indent=1)
if __name__=='__main__':run()
