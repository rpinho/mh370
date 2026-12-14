from route import *
pts=np.array([[float(r['longitude']),float(r['latitude'])]for r in csv.DictReader(open('centroids.csv'))])
D=distance(pts,pts,G);T,order=dp(D)
rows=next(rows for k,rows in datasets()if k=='phase3')
p=np.array([r[1:]for r in rows]);R=distance(p,pts,G)
def travel(h,cap,a):
 h=np.maximum(h,0);tau=cap/a;r=np.minimum(tau,h)
 return r*r*a/2+cap*(h-r)
def compute(cap,acc,stay):
 a=acc*3600**2/1852
 i,j=np.triu_indices(len(p)-1)
 q=((j-i)>=32)&((j-i)<=66);i,j=i[q],j[q]
 def lower(k,f,dx):
  # If stop begins before this cell then position is identical to previous fix.
  left=travel(f+dx-stay,cap,a)
  right=travel(1-f,cap,a)
  return np.maximum(0,np.maximum(R[k]-left[:,None],R[k+1]-right[:,None]))
 for dep in range(15):
  n=2**dep
  x=i//n;y=j//n
  s=(i%n)/n;t=(j%n)/n
  L=lower(x,s,1/n);M=lower(y,t,1/n)
  h=np.minimum(65,y+t+1/n-x-s)
  z=(L[:,:,None]+T+M[:,None,:]).min(axis=(1,2))
  margin=h-33-z/3.665
  # All removed boxes have a negative bound.
  if dep==0:old=-np.inf
  best=max(old,margin.max())
  if best<0 or dep==14:break
  keep=margin>=0
  if not keep.all():old=max(old,margin[~keep].max())
  assert old<0
  if sum(keep)>30000:break
  i=np.repeat(i[keep]*2,4)+np.tile([0,1,0,1],sum(keep));j=np.repeat(j[keep]*2,4)+np.tile([0,0,1,1],sum(keep))
  sel=(j-i-1)<=130*n
  i,j=i[sel],j[sel]
 print(cap,acc,round(stay*60),'bins',n,'upper spare minutes incl discarded',round(best*60,5))
rng=np.random.default_rng(276)
h=rng.uniform(-.25,1,8192);a=50
assert np.allclose(travel(h,15,a),np.where(h<=0,0,np.where(h<.3,25*h*h,15*h-2.25)))
assert np.all(travel(h,15,a)<=15*np.maximum(0,h)+1e-10)
for acc in [.03,.06,.1,.2,1,1e6]:
 compute(15,acc,1/3)
