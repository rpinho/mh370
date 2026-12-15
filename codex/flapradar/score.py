from sample import *
from collections import defaultdict
a=np.genfromtxt('samples.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
def qc(mode):
 good=(a['cf']==0)&(a['obs']>20)&(a['obs']<45)&(a['cap']>20)&(a['cap']<45)&(a['sig']>0)&(a['sig']<5)
 return good&((a['rf']&~int(mode))==0)
def groups(p,r,mode):
 z=defaultdict(list)
 for k in np.unique(a['k']):
  for b in range(3):
   d=a[(a['k']==k)&(a['b']==b)&qc(mode)&(a[p]<=r)]
   if len(d)>=8 and g.inv(d['x'][0],d['y'][0],d['x'][-1],d['y'][-1])[2]>=1e5:z[k].append(d)
 return z
def center(v):
 return v-v.mean(axis=-1,keepdims=True)
def loss(o,m):
 return np.mean(center(o-m)**2,axis=-1)
def scores(z,width):
 return np.array([[np.mean([loss(v[c],v[k+str(width)]) for v in beams]) for c in ('obs','cap') for k in ('h','b')] for beams in z.values()])
def ctrls(z,noise,seed,scale=1):
 rng=np.random.default_rng(seed);n=4096
 al=[]
 for k,beams in z.items():
  sims=[]
  shared=rng.normal(size=(n,1))
  for d in beams:
   w=d['sig'];h,b=d['h120'],d['b120'];ox=d['obs']
   s=np.abs(d['i'][:,None]-d['i'])*10
   corr=np.exp(-s/100)
   e=rng.normal(size=(n,len(d)))
   if noise=='corr':e=e@np.linalg.cholesky(corr).T
   if noise=='pass':e=shared
   if noise=='shuffle':
    e=rng.permuted(np.tile(center(ox),(n,1)),axis=1)
   else:e=e*w
   diff=(h-b)*scale
   sims.append(np.array([loss(e+diff,0)-loss(e,0),loss(e-diff,0)-loss(e,0),loss(e-b,0)-loss(e-h,0)]))
  al.append(np.mean(sims,axis=0))
 u,v,w=np.mean(al,axis=0)
 assert np.allclose((u+v).std(),0)
 return np.mean(u>0),np.mean(v>0),np.mean(w>0)
if __name__=='__main__':
 print('pass nearest distances and QC counts then footprint min,max and uncertainty median')
 for k in np.unique(a['k']):
  d=a[a['k']==k];print(k,len(d),round(d['h'].mean(),3),*[round(d[c].min(),2) for c in ('FD','H','B')],sum(qc(3072)&(a['k']==k)),round(d['near'].min(),2),round(d['far'].max(),2),round(np.median(d['sig']),3))
 z=groups('FD',200,3072);print('retained',len(z),sum(map(len,z.values())))
 for k,beams in z.items():
  for d in beams:
   print(k,d['b'][0],len(d),'centered rms obs cap H B H-B',*[round(np.std(v),4) for v in (d['obs'],d['cap'],d['h120'],d['b120'],d['h120']-d['b120'])])
 for n in ('indep','corr','pass','shuffle'):
  for seed in (483,371):
   print(n,seed,'recovered H B baseline H preference',np.round(ctrls(z,n,seed),4))
   if n=='corr':print(n,'10x',np.round(ctrls(z,n,seed,10),4))
 print('rms by pass H B Hcap Bcap')
 for k,d in zip(z,scores(z,120)): print(k,np.round(np.sqrt(d),4))
 with open('stress.csv','w') as f:
  print('site,radius,flags,width,passes,beams,samples,rmsH,rmsB,rmsHcap,rmsBcap,votesH,votesHcap',file=f)
  for p in ['FD','H','B']:
   for r in (200,150,100):
    for mode in (3072,0,3200):
     z=groups(p,r,mode)
     for w in (120,0,90,150):
      s=scores(z,w)
      val=['']*6 if len(s)==0 else [*np.round(np.sqrt(s.mean(0)),5),*(s[:,::2]<s[:,1::2]).sum(0)]
      print(p,r,mode,w,len(z),sum(map(len,z.values())),sum(len(d) for q in z.values() for d in q),*val,sep=',',file=f)
