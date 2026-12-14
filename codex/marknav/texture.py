from maps import *
import cv2
cv2.setNumThreads(1)
img=np.asarray(Image.open('hes69.jpeg')).astype(float)
yy,xx=np.indices(img.shape[:2])
forbidden=((xx>=266)&(xx<=670)&(yy>=558)&(yy<=675))|((xx>=571)&(xx<=1072)&(yy>=289)&(yy<=399))
forbidden|=(yy>75)&(yy>605-.94*xx)&(yy<800-xx)&(xx<645)
unsafe=ndi.binary_dilation(forbidden,iterations=14)|(xx<12)|(yy<12)|(xx>1114)|(yy>731)
blocks=(xx//96+3*(yy//96))%4
# independent hold-out blocks for cross-correlation
train=(~unsafe)&(blocks!=1)
test=(~unsafe)&(blocks==1)
def norm(z):
 z=z.astype(float)
 w=z-ndi.gaussian_filter(z,8)
 return np.clip(w/np.sqrt(4+ndi.gaussian_filter(w*w,6)),-3,3)
def fields(name):
 a=np.load('base.npz')[name]
 z=cv2.resize(a,(1351,921),interpolation=cv2.INTER_AREA)
 dy,dx=np.gradient(ndi.gaussian_filter(z,.9))
 for key,b in [('nw',dx+dy),('ne',dy-dx),('n',dy),('w',dx),('up',z)]:yield key,norm(b)
def get(a,mask=None):
 m=np.uint8(np.clip(127+a*48,0,255))
 k,v=cv2.SIFT_create(nfeatures=4200,contrastThreshold=.055).detectAndCompute(m,None if mask is None else mask.astype('uint8'))
 return np.asarray([q.pt for q in k]),v
def match():
 aims=[]
 for field in [img.mean(2),img[:,:,1],img[:,:,2]-img[:,:,0]]:
  aims.append(get(norm(field),train))
 rows=[]
 for name in ['eto','gmt']:
  for key,z in fields(name):
   p,v=get(z)
   for t,(q,w) in enumerate(aims):
    matches=cv2.BFMatcher().knnMatch(w,v,k=2)
    near=[a for a,b in matches if a.distance<b.distance*.87]
    l=np.array([q[m.queryIdx]for m in near])
    r=np.array([p[m.trainIdx]for m in near])
    if len(l)<4:continue
    M,mask=cv2.estimateAffine2D(l,r,ransacReprojThreshold=8,maxIters=50000,confidence=.999)
    f=mask[:,0]==1
    print(name,key,t,len(near),sum(f),np.round(M.flatten(),3))
    rows.extend([[name,key,t,*a,*b]for a,b in zip(l[f],r[f])])
 import csv
 with open('matches.csv','w')as fp:
  csv.writer(fp).writerows(rows)
if __name__=='__main__':match()
