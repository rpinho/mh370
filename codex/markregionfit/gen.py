import sys
sys.path.insert(0,'../../markflowpath/src')
from paired import *
def go():
 times=list(range(45,91,5));full={}
 with ProcessPoolExecutor(3)as pool:
  for seed,T,z in pool.map(job,[(seed,T)for T in times for seed in seeds]):
   full.setdefault(T,[]).append(z)
 keep=np.all(np.array([[filters(z)['normal40'] for z in vals]for vals in full.values()]),axis=0)
 print('common',keep.sum(1))
 assert keep.sum()==6215
 B=np.array([[fine(*z[:2,m],G.normal(np.ones(m.sum())))for z,m in zip(full[t],keep)]for t in times])
 avg=np.average(B,axis=1,weights=keep.sum(1))
 for end,n in [(75,7),(90,10)]:assert np.array_equal(avg[:n].mean(0),np.load('../../markflowpath/src/45_%d.npy'%end))
 np.savez('times.npz',grids=B,weights=keep.sum(1))
if __name__=='__main__':go()
