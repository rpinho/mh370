from audit import *
from scipy.spatial import cKDTree
def run_checks():
 a=np.load('register.npz')
 eq=a['20140006S'];inv=a['20200002S']
 assert (inv&changed).sum()==547
 assert np.all(eq[np.logical_or.reduce([distance(x,y)<=3 for x,y in loc.values()])])
 assert not np.isfinite(np.load('independent.npz')['value']).any()
 # nearest supported GEBCO centre via spherical chord, corrected with ellipsoidal geodesic
 xx,yy=np.deg2rad(X),np.deg2rad(Y)
 xyz=np.stack((np.cos(xx)*np.cos(yy),np.sin(xx)*np.cos(yy),np.sin(yy)),axis=2)
 far=(T==11)&~ok
 d,i=cKDTree(xyz[ok]).query(xyz[far],k=4)
 rr=g.inv(np.repeat(X[far,None],4,axis=1),np.repeat(Y[far,None],4,axis=1),X[ok][i],Y[ok][i])[2].min(axis=1)
 f=np.zeros_like(far);f[far]=rr>1000
 print('Beyond 1 km from sampled Phase 1 support',f.sum(),'overlap Investigator',np.sum(f&inv),'within Site 1',np.sum(f&oi))
 assert f.sum()==430 and np.sum(f&inv)==417 and np.sum(f&oi)==0
 print('Latitude and longitude extrema',Y[f].min(),Y[f].max(),X[f].min(),X[f].max())
 print('Changes in overlap',np.sum(inv&changed),'of',np.sum(changed),'cells')
 print('Investigator support',inv.sum(),'cells. Adjacent fit sensitivity to offsets in projected east-west and north-south grid cells.')
 for step in (1,3,6,12):
  for axis in (0,1):
   for n in (-step,step):
    q=np.roll(inv,n,axis=axis)
    if axis==0:
     if n<0:q[n:]=False
     else:q[:n]=False
    else:
     if n<0:q[:,n:]=False
     else:q[:,:n]=False
    print('step',n,'axis',axis,'agreement',np.sum(changed&q))
if __name__=='__main__':run_checks()
