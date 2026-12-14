from propagate import *
def assess(rows,name):
 with chdir(base/'southmask'):scan=load()
 ia=[r for r in rows if int(r['passed'])]
 x,y=np.array([[float(r['lon']),float(r['lat'])]for r in ia]).T
 seen=scan(x,y)
 rng=np.random.default_rng(734)
 a=np.r_[np.arange(0,360,5),rng.uniform(0,360,64)]
 d=np.r_[np.full(72,1000.),np.sqrt(rng.uniform(0,1,64))*1000]
 u,v,_=c.g.fwd(np.repeat(x,len(a)),np.repeat(y,len(a)),np.tile(a,len(x)),np.tile(d,len(x)))
 q=scan(u,v)
 keys=['display','dt_vector','atsb','oi18','oi25']
 for j,r in enumerate(ia):
  r.update({k:int(z[j])for k,z in seen.items()})
  r.update({k+'_1km':int(q[k].reshape(-1,len(a))[j].sum())for k in keys})
 e.write(name,ia)
 for m in sorted(set(r["mode"]for r in ia)):
  b=[r for r in ia if r['mode']==m]
  print(m,len(b),[(k,sum(r[k]for r in b)) for k in seen],sum(r['display_1km']==0 for r in b),sum(r['display_1km']==136 for r in b))
if __name__=='__main__':assess(e.read('flight.csv'),'overlay')
