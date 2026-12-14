import cv2 as cv,numpy as np,fitz,hashlib
cv.setNumThreads(1)
cv.setRNGSeed(5231)
def pixels(n,i):
 with fitz.open('raw/'+n+'.pdf') as f:
  a=f.extract_image(i)['image']
  return cv.imdecode(np.frombuffer(a,np.uint8),0),hashlib.sha256(a).hexdigest()

def key(im):
 pts,desc=cv.SIFT_create().detectAndCompute(im,None)
 return np.array([p.pt for p in pts]),desc

def test(A,B):
 a,ah=pixels(*A)
 b,bh=pixels(*B)
 p,v=key(a)
 q,w=key(b)
 pairs=[m for m,n in cv.BFMatcher().knnMatch(v,w,k=2) if m.distance<.70*n.distance]
 print(A,B,'same_bytes',ah==bh,'ratio',len(pairs),end=' ')
 if len(pairs)<10:
  print('indeterminate')
  return
 x=p[[m.queryIdx for m in pairs]]
 y=q[[m.trainIdx for m in pairs]]
 H,mask=cv.findHomography(x,y,cv.RANSAC,3)
 def score(x,y):
  return np.linalg.norm(cv.perspectiveTransform(x[None,:,:],H)[0]-y,axis=1)
 d=score(x,y)
 ok=d<=3
 r=np.random.default_rng(623)
 s=r.permutation(y)
 n=len(d)
 null=[(score(x,r.permutation(y))<=3).sum() for k in range(4096)]
 print('inliers',ok.sum(),'median_px',round(np.median(d),2),'xspan_yspan',np.round(np.ptp(x[ok],axis=0)/a.shape[::-1],3),'max_shuffle',max(null))
def controls():
 r=np.random.default_rng(521)
 x=r.random((4096,2))*500
 H=np.array([[1.2,-.02,15.0],[.04,1.03,7],[1e-4,1e-4,1]])
 a=np.c_[x,np.ones(len(x))]@H.T
 y=a[:,:2]/a[:,2,None]
 y+=r.uniform(-.5,.5,y.shape)
 bad=r.random((4096,2))*500
 p,q=np.vstack((x,bad)),np.vstack((y,r.permutation(y)))
 h,_=cv.findHomography(p,q,cv.RANSAC,3)
 d=np.linalg.norm(cv.perspectiveTransform(p[None,:,:],h)[0]-q,axis=1)
 print('injected, spurious',int((d[:4096]<=3).sum()),int((d[4096:]<=3).sum()))
 assert d[:4096].max()<3 and (d[4096:]<=3).sum()<10
controls()
test(('u2',5),('u4',40))
test(('minchin',42),('u18',18))
test(('minchin',42),('u10',17))
test(('japan',85),('oi19',69))
test(('japan',85),('u18',18))
test(('minchin',42),('oi19',69))
test(('u2',12),('u2',14))
test(('swire',191),('u18',18))
