from fit import *
from scipy.signal import savgol_filter
def early(r,wind=0.):
 t,x,y,h=r.T
 u,v=savgol_filter(r[:,1:3],11,2,axis=0,deriv=1).T*1852
 direction=np.array([u[5],v[5]])/np.hypot(u[5],v[5])
 u=u-wind*direction[0];v=v-wind*direction[1]
 vel=savgol_filter(h*.3048,11,2,deriv=1)
 E=h*.3048+(u*u+v*v+vel*vel)/(2*9.80665)
 return -savgol_filter(E,21,2,deriv=1)
def hit(v,th):
 ok=np.where(np.convolve((v>=th).astype(int),np.ones(10),mode='valid')>=10)[0]
 return int(ok[0])if len(ok)else -1
def tests():
 rng=np.random.default_rng(142)
 for j in range(4096):
  x=np.zeros(151);t=rng.integers(12,120);x[t:t+10]=rng.uniform(6,8,10)
  assert hit(x,6)==t
  x[t+4]=5
  assert hit(x,6)<0
 print('4096 persistence injections and broken runs')
def run():
 tests()
 ref=np.loadtxt('clock.csv',skiprows=1,delimiter=',')[:,3]
 for w in [-30,0,30]:
  vals=np.arange(5.5,8.6,.5)
  M=np.array([[hit(early(r,w),z)for z in vals]for r in runs])
  print('wind',w,'cols',vals,'then plot minus 120')
  print(np.column_stack([M,ref.round()]).astype(int))
  ok=(abs(M-ref[:,None])<20)
  print('within 20s',ok.sum(0))
  print('first 6 m/s times cases 3,4,5',M[[2,3,4],1])
if __name__=='__main__':run()
