from compare import *
import itertools,sys,math
from disks import project,infer
def signflip(z):
 total=0; extreme=0
 for k in range(len(z)+1):
  w=math.comb(len(z),k);total+=w
  if abs(2*k-len(z))>=abs(np.sign(z).sum()):extreme+=w
 return round(extreme/total,5)
def fixed(n):
 v=np.load(f'forcing{n}.npy'); rows=[]
 for d,day in enumerate([30,90]):
  for a,axis in enumerate(axes):
   ix=[0,2*a+1,2*a+2];block=v[:,d][:,:,:,:,ix,:]
   cond=(block[...,3]==0).all((1,2,3,4))
   sub=[(i,r)for i,r in enumerate(items) if cond[i] and obs[r['id'],r['day'],day]['valid']=='1']
   if len(sub)==0:continue
   for m in range(3):
    for j,grid in enumerate(['coarse','daily','spatial','native']):
     results=[]
     for i,r in sub:
      o=obs[r['id'],r['day'],day]
      err=[G.inv(float(o['x']),float(o['y']),*p[:2])[2]for p in block[i,m,j,1]]
      results.append(sum(1 if z>err[0]+.0001 else .5 if abs(z-err[0])<.0001 else 0 for z in err[1:])/2)
     z=np.array(results)
     assert set(z)<={0,.5,1}
     a1=z[z!=.5]-.5
     record=dict(days=day,model=m,grid=grid,axis=axis['label'],n=len(z),won=(z==1).sum(),split=(z==.5).sum(),lost=(z==0).sum(),balanced=round(z.mean(),5),id_sign=signflip(a1),worst=round(z.sum()/len([r for r in v[:,d]if np.isfinite(r).any()]),5))
     rows.append(record)
 refs=read('vote'+str(n))
 assert len(refs)==len(rows)
 for r in rows:
  ref,=[z for z in refs if all(str(r[k])==z[k]for k in ['days','axis','model','grid','n'])]
  assert abs(r['balanced']-float(ref['score']))<.000011
 output('sign'+str(n),rows)
def fixtures():
 rng=np.random.default_rng(553473)
 xy=rng.uniform([80,-42],[105,-30],(4096,2))
 loss,i=infer(xy,xy);assert np.all(i==np.arange(len(i)))and not loss.any()
 y=rng.permutation(xy)
 assert np.count_nonzero(infer(xy,y)[1]==np.arange(len(i)))<15
 tip=np.array([[92,-35],[89,-38]])
 for radius in [10,120]:
  bearing=rng.uniform(-180,180,len(xy))
  p=np.stack(G.fwd(*xy.T,bearing,np.full(len(xy),float(radius)*1e3))[:2],axis=1)
  assert abs(dist(p,xy)-radius).max()<1e-7
  assert abs(np.linalg.norm(project(p)-project(xy),axis=1)/radius-1).max()<.006
 assert signflip(np.ones(5))==.0625 and signflip(np.array([1,-1]))==1
 print('4096 nearest queries, permuted null, 8192 geodesics, exact label checks passed')
if __name__=='__main__':fixtures();fixed(int(sys.argv[1]))
