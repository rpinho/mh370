import sys,csv
sys.path.insert(0,'../../markstriptest/src')
import score as sc
from score import g,r,write,np
slope,vis,strip,outline,near=np.load('../../markalltiles/src/terrain.npy').astype(float)
def pod(q,maxp,mid,soft):return q*maxp/(1+np.exp((np.nan_to_num(slope)-mid)/soft))
base=(1-pod(vis,.9,15,3.5))*(1-pod(near,.9,18,4))
masks={'source':1-g.pod,**{k:(base*(1-pod(x,.85,18,4))).mean(2) for k,x in [('strip',strip),('outline',outline)]}}
S,N=[a<=100 for a in sc.dist[2:]]
assert not (S&N).any()
def masses(X):
 X=X/X.sum(axis=-1,keepdims=True)
 return X@np.stack([S.ravel(),N.ravel()],axis=1).astype(float)
rng=np.random.default_rng(475)
for i in range(64):
 j=rng.integers(0,2,64)
 pair=np.stack([np.flatnonzero(m.ravel())[rng.integers(0,m.sum(),64)] for m in [S,N]])
 W=np.zeros((64,S.size)); W[np.arange(64),pair[j,np.arange(64)]]=2;W[np.arange(64),pair[1-j,np.arange(64)]]=1
 assert (masses(W).argmax(1)==j).all()
 W[np.arange(64),pair[j,np.arange(64)]]=1
 assert (masses(W)==.5).all()
print('4096 mass controls passed')
R=list(csv.DictReader(open('../../markwindref/src/profiles.csv')))
x=np.array([float(t['lat'])for t in R])
assert np.array_equal(x,np.arange(-40,-19))
y=g.y
print(y.min(),y.max())
ok=(y>=x.min())&(y<=x.max())
basis=np.eye(len(x))
for w in [.5,1,2,3]:
 h=np.exp(-.5*((y[:,:,None]-x)/w)**2)
 h/=h.sum(2,keepdims=True)
 assert np.allclose(h.sum(2),1)
 if w==.5:bank={}
 bank[w]=h.reshape(-1,len(x))
def calc():
 for k,z in [('all',g.L),('none',np.ones_like(y)),('no_beach',g.wind*g.barn),('no_wind',g.wa*g.barn),('no_barnacle',g.wa*g.wind),('WA',g.wa),('t',g.wind),('barn',g.barn)]:yield k,'base',z
 for key in R[0]:
  if key=='lat':continue
  p=np.array([float(t[key])for t in R]);assert np.all(np.isfinite(p)) and p.min()>=0 and p.sum()>0
  p=g.normal(p)
  lin=np.interp(y,x,p)
  yield key,'linear',lin*ok
  yield key,'nearest',p[np.clip(np.rint(y+40).astype(int),0,20)]*ok
  yield key,'loglinear',np.exp(np.interp(y,x,np.log(np.maximum(p,1e-30))))*ok
  for w,H in bank.items():yield key,'sigma'+str(w),(H@p).reshape(y.shape)*ok
raw=list(csv.DictReader(open('../../markregionfit/src/regions.csv')))
match={(r['drift'],r['mask']):r for r in raw if r['flight']=='short' and r['radius']=='100'}
out=[];checks=0
A,B=g.normal(g.A),g.normal(sc.B['short'])
for k,method,L in calc():
 u=A*L;v=B*L
 for mode,U,V in [('fixed',g.normal(u),g.normal(v)),('joint',u,v)]:
  X=.75*U+.25*V
  for name,P in masks.items():
   a=U*P;b=V*P
   p=g.normal(X*P)
   sa,sb=p[S].sum(),p[N].sum()
   da=a[S].sum()-a[N].sum();db=b[S].sum()-b[N].sum()
   if mode=='fixed' and (k,name)in match:
    row=match[k,name];assert np.max(abs(np.array([sa,sb])-[float(row[t]) for t in ('south25','north25')]))<1e-11;checks+=1
   out.append([k,method,mode,name,sa,sb,sa-sb,da/(da-db) if da*db<0 else '',b.sum()/(3*a.sum()+b.sum())])
assert checks==15
write('sensitivity','profile method mix mask south north diff tie glide_post',out)
for row in out:
 if row[0] in ['all','none','t','B','B_pool','B_pool_no_flaperon','B_pool_strict_time','B_pool_unconditioned_matched_floor','no_barnacle'] and row[1]in ('base','linear') and row[3]=='strip':print(*row[:4],*np.round(row[4:6],4))
# Direct evidence update and randomly reassigned labels
p=.25
q=p*(B*g.L).sum()/(((1-p)*A+p*B)*g.L).sum()
assert np.allclose(g.score(A,B,g.L,c=p,joint=True)[0],g.score(A,B,g.L,c=q,joint=False)[0])
print('effective glide before coverage',q)
w=rng.lognormal(0,2,(4096,2));u=rng.uniform(.01,.99,4096)
component=rng.uniform(size=(4096,2,3))
component/=component.sum(2,keepdims=True)
e=w*np.stack([1-u,u],1)
direct=(component*e[:,:,None]).sum(1)/e.sum(1)[:,None]
c=e[:,1]/e.sum(1)
recalc=(1-c[:,None])*component[:,0]+c[:,None]*component[:,1]
assert np.max(abs(direct-recalc))<1e-12
bad=c[rng.permutation(len(c))]
err=np.abs(direct-((1-bad[:,None])*component[:,0]+bad[:,None]*component[:,1])).max(1)
assert (err>1e-8).sum()>=4080
print('scrambled disagreements',sum(err>1e-8))
