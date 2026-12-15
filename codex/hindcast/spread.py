from trajectory import *
# Stress tests. The same noise per scenario is used to stabilize comparisons.
def test(k,batch=384):
 p,w=initial(); n=len(p)
 ps=np.tile(p,(batch,1));ws=np.tile(w,batch)
 out=run(ps,ws,noise=k,seed=22014)
 d=measure(out).reshape(batch,n,6)
 assert np.isfinite(d).all()
 with open(f'spread{k}.csv','w') as fp:
  wr=csv.writer(fp)
  wr.writerow('site windage particles radial_nm_day_sqrt near10_any near25_any near10_level5 near25_level5 q10_level5_km median_level5_km q90_level5_km'.split())
  for name,f,a in zip(np.repeat(list(sites),3),w,d.transpose(1,0,2)):
   wr.writerow([name,f,batch,k,*[(a[:,i]<=r).sum() for i in (0,1) for r in (10,25)],*np.quantile(a[:,1],[.1,.5,.9]).round(3)])
for k in (5,2,10):test(k)
