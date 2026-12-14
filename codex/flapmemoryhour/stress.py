from report import *
from nulls import norm
def tests():
 m=scores();h=read('zalt');rng=np.random.default_rng(45671)
 # Compare normalized scatter about a straight chord over -12..+6h with that
 # under artificial smoothing nulls. Stress an alternative affine-noise perturbation proxy.
 def stats(p):
  x=p-p[:,0:1]
  motion=x[:,-1]-x[:,12]
  r=x[:,12]-x[:,6];g=x[:,6]
  stationary=norm(motion).mean()
  high=norm(np.diff(x,n=2,axis=1)).mean()
  turn=norm(x-x[:,-1:]*np.arange(19)[None,:,None]/18).max(axis=1)
  return np.array([stationary,norm(motion-r).mean(),norm(motion-g).mean(),high,turn.mean(),np.mean(turn<.1)])
 out=[];data=[]
 for i in np.unique(m['id'][(m['flag']==0)&(m['coast_km']<50)]):
  t,p,*_=h[i];sh=Transformer.from_crs(4326,'+proj=aeqd +lat_0=-20.5 +lon_0=56.5 +datum=WGS84',always_xy=True)
  pts=np.array(sh.transform(*p.T)).T/1000
  idx=np.searchsorted(t,m['hour'][(m['flag']==0)&(m['coast_km']<50)&(m['id']==i)])
  obs=pts[idx[:,None]+np.arange(-12,7)]
  v=stats(obs);data.append(v);out.append([str(i),0,len(idx),*v])
 v=np.array(data).mean(axis=0);print('Nearshore path diagnostics',v)
 out.append(['empirical',0,sum(r[2]for r in out),*v]);n=8192;j=np.arange(n)
 for d in [1,3,6,12,18,24,36,48,72]:
  q=rng.normal(size=(n,3+18//d,2)).cumsum(axis=1)
  phase=rng.integers(0,d,n)
  def line(z):
   f=(z+phase)/d;ii=f.astype(int)
   return q[j,ii]+(q[j,ii+1]-q[j,ii])*(f-ii)[:,None]
  smooth=np.stack([line(t)for t in range(19)],axis=1)
  a=rng.normal(size=(n,d+21,2)).cumsum(axis=1).cumsum(axis=1)
  avg=(a[:,d:d+19]-a[:,:19])/d
  for name,b in [('linear',smooth),('boxcar',avg)]:
   b*=v[0]/stats(b)[0]
   out.append([name,d,n,*stats(b)])
   # Add independent coordinate perturbations, set from empirical high-frequency scale.
   # E|median acceleration noise| is not used. E||second difference|| = sigma * sqrt(3 pi).
   sigma=v[3]/np.sqrt(3*np.pi)
   perturbed=b+rng.normal(size=b.shape)*sigma
   out.append([name+'_noise',d,n,*stats(perturbed)])
 with open('roughness.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['case','width_h','origins','stationary','recent','gap','second_diff','mean_max_departure_from_chord','fraction_within_100m'])
  for kind,d,n,*v in out:w.writerow([kind,d,n,*roundr(v)])
if __name__=='__main__':tests()
