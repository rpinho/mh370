from match import *
from collections import Counter
rng=np.random.default_rng(217942)
def shuffled(v):
 z=v.copy()
 m=np.isfinite(z)
 z[m]=rng.permutation(z[m]);return z
def roll(a,y,x):
 return np.roll(a,(y,x),(0,1))
def noise(s=1):
 a=gaussian_filter(rng.normal(size=X.shape),.9)
 return s*(a-a.mean())/np.std(a)
def trials(d,n=4096):
 choose=np.flatnonzero((sep>35)&(abs(dx)<3)&(abs(dy)<3))
 a=np.stack([use(v,'q5') for (t,j,k),v in d.items() if t=='A'])
 good=[m for m in a if np.isfinite(m[D<150]).sum()>=90]
 print('source days screened for controls',len(good))
 status=Counter()
 for i in range(n):
  k=rng.choice(choose);sx,sy=dx[k],dy[k]
  signal=noise(.65);z=check(signal,roll(signal,sy,sx)+.4)
  status['perfect_detect']+=int(z['reason']=='pass' and z['ix']==sx and z['iy']==sy)
  r=good[rng.integers(len(good))]
  blurred=roll(r,sy,sx)+noise(.35)
  f=check(r,blurred)
  success=f['reason']=='pass'
  status['noisy_pass']+=int(success)
  status['noisy_recover']+=int(success and np.hypot(f['ix']-sx,f['iy']-sy)<=1)
  status['noisy_raw']+=int(np.hypot(f['ix']-sx,f['iy']-sy)<=1)
  status['scramble_false']+=int(check(r,shuffled(blurred))['reason']=='pass')
  status['stationary_false']+=int(check(r,r+noise(.35))['reason']=='pass')
 print(n,status)
 assert status['perfect_detect']>=.98*n and status['scramble_false']<=.05*n
 z=np.indices(X.shape)[0]
 print('plane',check(z.astype(float),roll(z,2,1))['reason'])
 f=np.tanh((z-15)/2)
 print('front',check(f,roll(f,2,1))['reason'])
 assert check(f,roll(f,2,1))['reason']!='pass' and check(z.astype(float),roll(z,2,1))['reason']!='pass'
def scramble(d):
 for tag in 'AG':
  for rad in [150,75]:
   choices=[]
   stats=[]
   for slot in (0,1):
    keys=[k for k in d if k[0]==tag and k[2]==slot]
    z=[use(d[k],'q5') for k in keys]
    grid=np.zeros((len(keys),len(keys)),dtype=int);timeline=[]
    for i,(_,day,_) in enumerate(keys):
     for j,(_,end,_) in enumerate(keys):
      if i==j:continue
      val=check(z[i],z[j],rad,d[keys[i]][2],d[keys[j]][2])
      grid[i,j]=val['reason']=='pass'
      if end==day+3:timeline.append((i,j))
    ii,jj=np.array(timeline).T
    p=rng.permuted(np.tile(np.arange(len(keys)),(4096,1)),axis=1)
    choices.append(np.sum(grid[p[:,ii],p[:,jj]],axis=1))
    stats.append(grid[ii,jj].sum())
   a=np.sum(choices,axis=0)
   print('date scramble',tag,rad,'real',sum(stats),'null mean',np.mean(a),'null p>=count',np.mean(a>=sum(stats)))
if __name__=='__main__':
 d=read();trials(d);scramble(d)
