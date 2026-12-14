from test import *
ph=np.asarray(Image.open('records/proposal')).astype(float)[320:900,660:1500]
iy,ix=np.indices(ph.shape[:2])
pts=np.array([[221,510,184,360],[242,536,232,420],[360,395,491,138],[370,405,511,154],[294,455,319,250],[302,463,340,268],[382,395,523,168],[363,372,496,85]])
mask=(iy>58)&(iy<520)&(ix>60)&(ix<800)&((ix+iy*1.16<525)|(ix+iy*1.16>795))&~((ix>=390)&(iy>=325)&(iy<445))&~((ix<275)&(iy<125))&~((ix<305)&(iy>430))
def pos(f,p):
 q=np.c_[np.array(p),np.ones(len(p))]@f.T
 return q[:,:2]/q[:,2:]
def view(src,H,m):
 q=pos(np.linalg.inv(H),np.column_stack((ix.ravel(),iy.ravel())))
 p=tran(reg(reverse(m),q), '32746',True)
 r=((p-[78,-20])*[60,-60]).reshape(580,840,2).astype('f4')
 z=cv2.remap(src,r,None,cv2.INTER_LINEAR)
 dy,dx=np.gradient(ndi.gaussian_filter(z,1.1))
 return norm(dy-dx).astype('f4')
def iterate(src,H,m,train,aa):
 for w,r,cut,tol in [(21,36,.47,10),(20,22,.45,6),(16,14,.48,4),(16,10,.45,4)]:
  ref=view(src,H,m)
  # pad maps to old cor dimensions
  pad=((0,162),(0,289))
  t=cor(np.pad(aa,pad),np.pad(ref,pad),np.pad(train,pad),w,r,16)
  use=t[:,4]>=cut
  if use.sum()<10:return H
  p=t[use,:2];q=p+t[use,2:4]
  mid,f=cv2.findHomography(q,p,cv2.RANSAC,tol)
  if f is None or sum(f[:,0])<10:return H
  H=mid@H
  print('round',len(t),sum(use),sum(f[:,0]),np.round(np.quantile(t[:,5],[.25,.5,.75]),3))
 return H
def run():
 m=np.asarray(json.load(open('registered.json'))['etopatch'])
 H=np.linalg.lstsq(np.c_[pts[:,:2],np.ones(len(pts))],pts[:,2:],rcond=None)[0]
 H=np.c_[H,[0,0,1]].T
 test=mask&((ix//84+iy//84)%4==2)
 train=mask&~ndi.binary_dilation(test,iterations=8)
 print('initial',H,'n',train.sum(),test.sum())
 out={}
 for name in ['eto','gmt']:
  x=np.load('base.npz')[name];aa=norm(ph.mean(2)).astype('f4')
  for key,a in [('seed',H),('fit',iterate(x,H,m,train,aa))]:
   z=view(x,a,m)
   print(name,key,'scores',np.round([np.corrcoef(aa[q],z[q])[0,1]for q in [train,test]],3),'control residual',np.round(pos(a,pts[:,:2])-pts[:,2:],2))
   out[name+key]=a.tolist()
 json.dump(out,open('photo.json','w'),indent=1)
if __name__=='__main__':run()
