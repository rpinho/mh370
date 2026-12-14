from refine import *
from scipy.optimize import minimize
import hashlib
roi=(xx>=200)&(xx<=395)&(yy>=380)&(yy<=540)&(xx+yy>=710)&(xx+yy<=810)
def color(z,w=40):
 return (np.linalg.norm(z-[20,149,108],axis=-1)<w),(np.ptp(z,axis=-1)<33)&(z.mean(-1)>=65)&(z.mean(-1)<=140)
def calibration():
 rng=np.random.default_rng(1617)
 for base,group in [([20,149,108],0),([96,105,110],1)]:
  injected=np.array(base)+rng.uniform(-6,6,(4096,3))
  t=color(injected)
  assert t[group].all() and not t[1-group].any()
 print('color 4096 each correct')
 # separate fit recovery and displaced, scrambled pairs
 tar=rng.uniform([-900,5000],[1300,8000],(4096,12,2))
 tar=np.concatenate([tar,np.ones((*tar.shape[:2],1))],axis=2)
 ref=np.array([[.344,0],[0,-.343],[110,2582]])
 sites=tar@ref+rng.uniform(-.5,.5,tar.shape[:2]+(2,))
 for key,q in [('true',sites),('scramble',np.roll(sites,3,axis=1)),('displaced',sites+[10,-10])]:
  mat=np.linalg.pinv(tar)@q
  dist=np.linalg.norm(tar@mat-sites,axis=2).mean(1)
  print(key,np.quantile(dist,[0,.5,1]),sum(dist<1))
  assert np.all(dist<1)if key=='true' else np.all(dist>1)
def patch(z,p,r):
 return z[p[1]-r:p[1]+r,p[0]-r:p[0]+r]
def guard():
 avoid=unsafe|forbidden2|roi
 for x,y,u,v in known:avoid|=(xx-x)**2+(yy-y)**2<45**2
 notest=ndi.binary_dilation(test2,iterations=18)
 interiortrain=train2&~avoid&~notest
 finaltest=test2&~avoid
 print('train test frac',interiortrain.sum(),finaltest.sum(),finaltest.sum()/(interiortrain.sum()+finaltest.sum()))
 return interiortrain,finaltest
def update(a,m,kind,src,train0):
 # refit rough landmark seed from scratch using a safety margin
 for w,r,th,tol in [(17,52,.43,7),(17,22,.45,4),(15,12,.45,2.5),(15,6,.42,2.5)]:
  t=cor(a,terrain2(src,m,kind),train0,w,r,16)
  t=t[t[:,4]>th]
  p=t[:,:2]+t[:,2:4];q=np.ascontiguousarray(t[:,:2])
  assert q.flags.c_contiguous and q.shape==p.shape
  if len(p)<16:return None
  _,f=cv2.estimateAffine2D(p,q,ransacReprojThreshold=tol,maxIters=50000,confidence=.999)
  if f is None or f.sum()<10:return None
  f=f[:,0]>0
  m=np.c_[m,[0,0,1]]@fit(p[f],q[f])
 return m
def direct(src,train0):
 # independent direct chart contrast versus relief derivative. Use numerically broad initial coarse scale.
 i,j=np.where(train0&(xx%4==0)&(yy%4==0))
 v=norm(img[:,:,1])[i,j]
 dy,dx=np.gradient(ndi.gaussian_filter(src,2.1))
 g=norm((dy-dx)*.01*100)
 pj=Transformer.from_crs(32746,4326,always_xy=True)
 # table interpolation in the UTM frame for fast objective
 y0,x0=np.mgrid[5300:7700:4,-400:3500:4]
 lon,lat=pj.transform(x0*1e3,y0*1e3)
 shade=ndi.map_coordinates(g,[(-lat-20)*60,(lon-78)*60],order=1)
 def objective(par):
  sx,sy,tx,ty=par
  z=ndi.map_coordinates(shade,[((ty-i)/sy-5300)/4,((j-tx)/sx+400)/4],order=1)
  return -np.corrcoef(z,v)[0,1]
 # solve independently from roughly rounded UTM guess
 res=minimize(objective,[.344,.343,110.,2582.],method='Nelder-Mead',options=dict(xatol=1.e-5,fatol=1.e-7,maxiter=600,initial_simplex=np.array([.344,.343,110.,2582.])+np.r_[np.zeros((1,4)),np.diag([.001,.0005,2.,2.])]))
 sx,sy,tx,ty=res.x
 print('direct',res.success,np.round(res.x,6),round(float(-res.fun),5))
 return np.array([[sx,0],[0,-sy],[tx,ty]])
def run():
 for k,u,dig in json.load(open('retrieved.json')):assert hashlib.sha256(Path(k).read_bytes()).hexdigest()==dig
 calibration()
 tr,te=guard()
 A=norm(img.mean(2)).astype('f4')
 out={};w=[]
 for name in ['eto','gmt']:
  src=np.load('base.npz')[name]
  good={}
  for kind in ['32746','32747','32748','3857','eq']:
   m=update(A,first(kind),kind,src,tr)
   if m is None:continue
   b=terrain2(src,m,kind)
   val=np.corrcoef(A[tr],b[tr])[0,1]
   good[kind]=(val,m)
   print('fit',name,kind,round(float(val),5))
  k=max(good,key=lambda key:good[key][0])
  assert k=='32746'
  for key,m in [('patch',good[k][1]),('direct',direct(src,tr))]:
   out[name+key]=m.tolist()
   print('testing',name,key,np.round(m.ravel(),5))
   t=details(src,k,A,m,te)
   b=terrain2(src,m,k)
   rng=np.random.default_rng(47260)
   i,j=np.where(te)
   ii=rng.choice(len(i),1024,replace=False);i=i[ii];j=j[ii];v=A[i,j];v-=v.mean();v/=np.linalg.norm(v)
   val=v@b[i,j]/np.linalg.norm(b[i,j]-b[i,j].mean())
   theta=rng.uniform(0,2*np.pi,4096);r=rng.uniform(20,70,4096)
   x=np.rint(r*np.sin(theta)).astype(int);y=np.rint(r*np.cos(theta)).astype(int)
   z=b[(i+y[:,None])%742,(j+x[:,None])%1129]
   z-=z.mean(1,keepdims=True)
   corrs=(z@v)/np.linalg.norm(z,axis=1)
   print('held out',round(float(val),4),np.round(np.quantile(corrs,[.05,.5,.95,1]),4),sum(corrs>=val))
   assert val>max(corrs) and val>.24
   w.extend([[name,key,*row]for row in t])
 json.dump(out,open('registered.json','w'),indent=1)
 with open('heldout.csv','w')as fp:csv.writer(fp,lineterminator='\n').writerows(w)
if __name__=='__main__':run()
