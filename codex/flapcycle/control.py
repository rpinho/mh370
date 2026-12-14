from compare import *
import itertools
def run():
 rows=list(csv.DictReader(open('episodes.csv')))
 def col(k):return np.array([float(i[k])for i in rows])
 d=col('dt_s')
 t=np.array([(dt.datetime.fromisoformat(r['start'])-origin).total_seconds()/86400 for r in rows])+d/172800
 x,y=col('x0'),col('y0')
 az,_,dist=G.inv(x,y,col('x1'),col('y1'))
 obs=np.c_[np.sin(np.deg2rad(az)),np.cos(np.deg2rad(az))]*dist[:,None]/d[:,None]
 ret=[]
 for name,fn in (bran()|hycom()).items():
  P=np.array([fn(np.c_[t*0+time,y,x])for time in t])
  sel=np.isfinite(P).all((0,2))
  p=P[sel][:,sel];o=obs[sel]
  n=len(o);I=np.arange(n);idx=np.asarray(list(itertools.permutations(I)))
  score=norm(p[idx,I]-o).mean(1)
  fixed=norm(o).mean();clim=norm((p.sum(0)-p[I,I])/(n-1)-o).mean()
  print(name,n,score[0],sum(score<=score[0]),len(idx),fixed,clim)
  ret.append([name,n,score[0],sum(score<=score[0]),len(idx),np.median(score),fixed,clim])
  predicted=p[I,I];a=np.degrees(np.arctan2(*predicted.T));lon,lat,_=G.fwd(x[sel],y[sel],a,norm(predicted)*d[sel]);e=G.inv(lon,lat,col('x1')[sel],col('y1')[sel])[2]
  assert np.max(abs(e-norm(predicted-o)*d[sel]))<.001
  # Check paired vector perturbations and reversal of the order of the fixes.
  rng=np.random.default_rng(507)
  test=rng.normal(size=(8192,n,2))
  planted=predicted+test
  assert np.max(abs((planted-test)-predicted))<1e-12
  assert np.min(norm(planted-test[:,::-1,:]-predicted).mean(1))>.01
 with open('shuffle.csv','w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('model n mae rank total median stationary other_dates_mean'.split());w.writerows(ret)
if __name__=='__main__':run()
