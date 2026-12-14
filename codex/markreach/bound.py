from route import *
def radius(d,step,cap):
 # Lower bound on distance from any point in the interval to each target.
 return np.maximum.reduce([d[:-1]-cap*step,d[1:]-cap*step,(d[:-1]+d[1:]-cap*step)*.5,np.zeros_like(d[1:])])
def oracle():
 rng=np.random.default_rng(115);n=4096
 X=rng.normal(size=(n,2))*14
 r=rng.uniform(1,20,n)
 theta=rng.uniform(0,2*np.pi,n)
 end=X+np.stack([np.cos(theta),np.sin(theta)],axis=1)*r[:,None]
 p=rng.uniform(0,1,n)
 mid=X+(end-X)*p[:,None]+rng.normal(size=(n,2))*3
 speed=np.linalg.norm(mid-X,axis=1)+np.linalg.norm(mid-end,axis=1)
 d=np.array([np.linalg.norm(X,axis=1),np.linalg.norm(end,axis=1)])
 L=radius(d,1,speed)[0]
 assert (L<=np.linalg.norm(mid,axis=1)+1e-9).all()
 assert (radius(d,1,r)[0]<=np.linalg.norm(X+(end-X)*p[:,None],axis=1)+1e-9).all()
 print('injected bends and segments OK',n)
def bounds(pts,rows,k,step):
 pos=np.array([r[1:]for r in rows])
 t=np.array([(r[0]-rows[0][0]).total_seconds()/3600 for r in rows])
 assert np.all(np.diff(t)==step)
 speed=distance_abs=G.inv(*pos[:-1].T,*pos[1:].T)[2]/1852/step
 assert max(speed)<15
 D=distance(pts,pts,G);T,order=dp(D)
 d=distance(pos,pts,G)
 for mode,cap in [('straight',speed[:,None]),('15',15),('20',20)]:
  L=radius(d,step,cap)
  i,j=np.triu_indices(len(L))
  dtmin=(j-i-1)*step
  for life in [60,65,76]:
   sel=dtmin<=life;a=i[sel];b=j[sel];h=np.minimum((b-a+1)*step,life)
   ds=(L[a]+L[b])
   upper=(h-3)[:,None]-ds/3.665
   single=upper.max(axis=0)
   X=(L[:,:,None]+T).min(axis=1)
   allten=(h-3-(X[a]+L[b]).min(axis=1)/3.665)/10
   print(k,mode,life,'full up',round(allten.max(),4),'single min max',round(min(single),3),round(max(single),3),'at least six h',sum(single>=6))
 if k=='Jan':
  r=next(r for r in csv.DictReader(open('routes.csv'))if r['period']=='phase3'and r['cap']=='3'and r['lifetime']=='65' and r['model']=='ellipsoid')
  first,last=[next(z for z,q in enumerate(rows) if str(q[0])==r[tag])for tag in ['launch','end']]
  goal=float(r['distance_nm']);best=np.inf;count=0
  for s in itertools.permutations(range(10),3):
   rem=sorted(set(range(10))-set(s))
   indices=np.array([s+w for w in itertools.permutations(rem)])
   val=d[first,indices[:,0]]+D[indices[:,:-1],indices[:,1:]].sum(axis=1)+d[last,indices[:,-1]]
   count+=len(val);best=min(best,min(val))
  assert count==3628800 and abs(best-goal)<.000051
  print('all orders',count,round(best,4))
oracle()
pts=np.array([[float(r['longitude']),float(r['latitude'])]for r in csv.DictReader(open('centroids.csv'))])
for k,rows in datasets():
 if k=='phase3':bounds(pts,rows,'Jan',1)
 if k=='tracking':
  bounds(pts,rows,'Dec1',.5)
  bounds(pts,[r for r in rows if r[0].day>=7],'Dec7',.5)
