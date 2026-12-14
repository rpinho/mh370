from maps import *
def first(x,y):
 a=x.argmax()
 d=y-x
 gap=d-d[a]
 f=np.divide(x[a]-x,gap,out=np.full_like(gap,np.inf),where=gap>0)
 b=f.argmin()
 if f[b]>1:
  assert y.argmax()==a
  return a,a,None
 t=f[b]
 assert (x+(t-1e-9)*d).argmax()==a and (x+(t+1e-9)*d).argmax()==b
 return a,b,t
rng=np.random.default_rng(2501)
for t in rng.uniform(.05,.95,4096):
 p=rng.permutation(20)
 x=np.zeros(20);x[p[0]]=t;x[p[1]]=0
 y=x.copy();y[p[1]]=1
 assert first(x,y)==(p[0],p[1],t)
 assert first(x,x)==(p[0],p[0],None)
missing=sc.L['cnt']==0
rows=[]
for f in sorted(Path('.').glob('tiles*.npy')):
 z=np.load(f)[:,:,8]
 rows.append([f.stem,missing.sum(),(z[missing]>.5).sum(),(z[missing]>.9).sum(),blk(z,(45,9)).mean(),*[g.score(g.A,q)[0][missing&(z>.5)].sum() for q in sc.B.values()]])
write('omissions','samples missing majority above90 block45 optimized short long',rows)
slope,visible,chart,orig,near=np.load('terrain.npy').astype(float)
S=np.nan_to_num(slope)
A=visible*u.terrain_pod(S,.9,15,3.5)
C=near*u.terrain_pod(S,.9,18,4)
D=u.terrain_pod(S,.85,18,4)
B=chart*D
full=((1-A)*(1-B)*(1-C)).mean(2)
rows=[]
for name,alt in [('remove_recent',(1-A)*(1-B)),('remove_earlier',(1-B)*(1-C)),('restore_outline',(1-A)*(1-orig*D)*(1-C)),('remove_trace',(1-A)*(1-C))]:
 for prior,q in sc.B.items():
  pre=g.score(g.A,q)[0]
  x,y=[g.blocks(pre*val).ravel() for val in [full,alt.mean(2)]]
  a,b,t=first(x,y)
  rows.append([name,prior,*divmod(a,22),*divmod(b,22),t, *[min((pre*v)[mask<=100].sum()/(pre*v).sum() for v in (full,alt.mean(2)))for mask in sc.dist]])
write('changes','test prior i j new_i new_j fraction_changed min63 min39 min43 min61',rows)
