from force import *
def controls():
 rng=np.random.default_rng(99912)
 n=4096
 h=rng.uniform(0,3000,n);v=rng.uniform(110,190,n);d=unit(rng.normal(size=(n,3)))
 lift=rng.uniform(.2,1.8,n);normal=unit(np.cross(d,rng.normal(size=(n,3))))
 pressure=rho(h)*v*v*S/2
 drag=.024*pressure+.047*(M*G*lift)**2/pressure
 T=rng.uniform(-.04,.06,n)
 a=G*lift[:,None]*normal+(T*G-drag/M)[:,None]*d-[0,0,G]
 check,l,_,_,_=balance(a,d*v[:,None],h)
 assert abs(check-T).max()<1.e-12 and abs(lift-l).max()<1.e-12
 for wrong in [a[rng.permutation(n)],rng.normal(size=a.shape),a-2*d*(T*G)[:,None]]:
  assert (abs(balance(wrong,d*v[:,None],h)[0]-T)<1e-8).sum()<10
 zero=balance(a-d*(T*G)[:,None],d*v[:,None],h)[0]
 assert abs(zero).max()<1e-12
 x,y=np.meshgrid(np.arange(3.),np.arange(3.));s=np.empty((2,3,3,4,3))
 for i in range(2):
  for j in range(4):
   s[i,:,:,j,0]=j*500;s[i,:,:,j,1]=2*x+y+i+j;s[i,:,:,j,2]=-x+y+3*i-j
 f=field({'m':s,'maxes':[3,3,4,0,0,1,1800]},'m')
 t,x,y,h=rng.uniform([0,0,0,0],[1,2,2,1499],(n,4)).T
 w=f(t*1800-tt,x,y,h)
 assert abs(w[:,0]-(2*x+y+t+h/500)).max()<1e-11 and abs(w[:,1]-(-x+y+3*t-h/500)).max()<1e-11
 print(n,'planted signed balances, zero controls and wind fixtures passed')
if __name__=='__main__':controls()
