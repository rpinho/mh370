import sys,csv
sys.path.insert(0,'../../markstriptest/src')
import score as sc
from score import g,r,write,np
from scipy.special import ndtr
slope,vis,strip,outline,near=np.load('../../markalltiles/src/terrain.npy').astype(float)
def pod(q,maxp,mid,soft):return q*maxp/(1+np.exp((np.nan_to_num(slope)-mid)/soft))
base=(1-pod(vis,.9,15,3.5))*(1-pod(near,.90,18,4))
masks={k:(base*(1-pod(x,.85,18,4))).mean(2)for k,x in [('strip',strip),('outline',outline)]}
S,N=[d<=100 for d in sc.dist[2:]]
w=g.A.sum(1)
d=g.d
def hist(x,sd=0):
 if not sd:return np.histogram(x,d)[0]/len(x)
 return np.diff(ndtr((d[:,None]-x)/sd).mean(1))
rng=np.random.default_rng(405)
injected=rng.uniform(d.min(),d.max(),4096)
assert np.array_equal(hist(injected)*4096,np.bincount(np.searchsorted(d,injected)-1,minlength=len(d)-1))
assert hist(injected+220).sum()==0
z0=np.diff(ndtr((d-6.97)/5.6));z1=np.diff(ndtr((d-11.91)/14))
assert np.max(abs(g.A-np.outer(w,.75*z0+.25*z1)))<1e-13
def read(seed):return list(csv.DictReader(open('samples%d.csv'%seed)))
def readx(seed):return np.array([float(r['cross_arc_nm']) for r in read(seed)])
x=np.concatenate([readx(i)for i in [30000,30197,30591]])
y=np.concatenate([readx(i)for i in [32000,32197,32591]])
for i in [30000,30197,30591]:
 for k,flag in [(i,'True'),(i+2000,'False')]:
  assert all(p['structural_breakup']==flag for p in read(k))
print('RAT: >25, >50, >90',*(sum(y>r) for r in [25,50,90]),'out',sum((y<d[0])|(y>d[-1])))
print('same Gaussian',*(round(1-ndtr((r-11.91)/14),6) for r in [25,50,90]))
models={'upstream':(z0,z1),'replace_glide':(z0,hist(y)),'replace_spiral':(hist(x),z1),'both':(hist(x),hist(y))}
for width in [2,5,10]:models['kernel'+str(width)]=(hist(x,width),hist(y,width))
for off in [0,197,591]:models['seed'+str(off)]=(hist(readx(30000+off)),hist(readx(32000+off)))
ref={(r['mask'],r['drift']):r for r in csv.DictReader(open('../../markregionfit/src/regions.csv'))if r['radius']=='100'and r['flight']=='short'}
rows=[]
for name,(u,v) in models.items():
 for rat in [0,.10,.25,.5]:
  a=(1-rat)*u+rat*v
  A=np.outer(w,a)
  for label,L in [('none',g.L*0+1),('all',g.L),('no_barnacle',g.wa*g.wind)]:
   U,V=[g.normal(q*L)for q in [A,sc.B['short']]]
   for mask,X in masks.items():
    for mix in [0,.1,.25]:
     q=g.normal(((1-mix)*U+mix*V)*X)
     t=g.blocks(q)
     i,j=np.unravel_index(t.argmax(),t.shape)
     ss,nn=q[S].sum(),q[N].sum()
     if name=='upstream' and mix==rat==.25:
      assert np.max(abs(np.array([ss,nn])-[float(ref[mask,label][k])for k in ['south25','north25']]))<1e-11
     rows.append([name,rat,mix,label,mask,ss,nn,i,j,t.max(),a.sum(),q[:,d[:-1]>=50].sum()])
write('effects','model rat mix drift mask south north i j top retained across50',rows)
for r in rows:
 if r[1]==r[2]==.25 and r[4]=='strip' and r[0]in ['upstream','both','replace_glide','kernel5']:print(r[0],r[3],np.round(r[5:7],5),*r[7:9],round(float(r[-1]),4))
