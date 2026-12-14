from rays import *
from scipy.interpolate import RegularGridInterpolator
def brute(profile,idx,h,slant):
 valid=np.zeros(len(profile),dtype=bool)
 for j in range(len(profile)):
  if j==idx:valid[j]=True;continue
  d=abs(V[j]-V[idx]);height=profile[idx]+h
  if slant and d*d+(height-profile[j])**2>1110**2:continue
  if not slant and d>1000:continue
  lo,hi=sorted((idx,j));a=V[lo+1:hi]
  line=height+(profile[j]-height)*(a-V[idx])/(V[j]-V[idx])
  valid[j]=np.all(line>=profile[lo+1:hi]-1e-8)
 return valid
def run():
 ij=sample(U)
 zi=RegularGridInterpolator((Y,X),Z)(np.stack([Y[0]-150*ij[0],X[0]+150*ij[1]],axis=-1))
 z=map_coordinates(Z,ij,order=1)
 assert np.max(abs(zi-z))<1e-6
 rng=np.random.default_rng(97531)
 n=0
 for S in [1600,1700,1800]:
  for H in [50,100,150]:
   for L in [1000,1110]:
    _,missing,intact=analyze(z,S,H,L,L==1110)
    for i in rng.choice(61,4,replace=False):
     a,b,c=[brute(zi[i],360+s*S//5,H,L==1110) for s in [-1,0,1]]
     assert np.array_equal(~missing[i],a|c)
     assert np.array_equal(~intact[i],a|b|c)
     n+=len(a)*3
 print('sightline checks',n)
run()
