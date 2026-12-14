from official import *
from scipy.special import logsumexp
# Independent seed panels for training and held-out simulation.
def tables():
 a=np.stack([np.load('../eventssrc/seed%d.npy'%s)for s in range(16)])
 for label,portion in [('train',a[:8]),('test',a[8:])]:
  for j in range(2):
   k=make(portion[:,j:j+1,2])
   for name in ['high_flaperon','mix']:
    p=k.probs_by_class[name].reshape(31,1540)
    p=.92*p/p.sum(1)[:,None]+.08/1540
    assert np.allclose(p.sum(1),1)
    yield (label,j,name),p
t=dict(tables())
rows=[]
for count in [3,10]:
 rng=np.random.default_rng(1784+count)
 n=31*256;idx=np.repeat(np.arange(31),256);cls=['high_flaperon']+['mix']*(count-1)
 for train in [0,1]:
  for gen in ['self','held','other','uniform','shuffle']:
   ll=np.zeros((31,n));seen=[]
   for k in cls:
    source=t['train'if gen=='self'else 'test',1-train if gen=='other'else train,k]
    if gen=='uniform':col=rng.integers(1540,size=n)
    else:
     col=np.concatenate([rng.choice(1540,256,p=p)for p in source])
     if gen=='shuffle':rng.shuffle(col)
    seen.append(col)
    ll+=np.log(t['train',train,k][:,col])
   p=softmax(ll,axis=0)
   arg=p.argmax(0);mean=np.arange(31)@p
   # Highest-mass 90% set with no arbitrary exclusion of tied bins.
   truth=p[idx,np.arange(n)];inside=((p>truth)*p).sum(0)<.9
   sharp=p.max(0)
   rows.append([count,cases[train],gen,n,np.mean(abs(arg-idx)<=2),np.mean(abs(mean-idx)<=2),np.median(abs(mean-idx))/2,inside.mean(),np.median(sharp),np.mean(sharp>.5),np.mean(logsumexp(ll,axis=0)-np.log(31)> -count*np.log(1540))])
   if gen in ('uniform','shuffle'):assert np.mean(abs(arg-idx)<=2)<.19
   if gen=='self':assert inside.mean()>.89 and np.mean(abs(arg-idx)<=2)>.19
save('injections','items model generator n mode_within_one mean_within_one median_mean_error_deg covered90 median_peak peak_over_half beats_uniform',rows)
