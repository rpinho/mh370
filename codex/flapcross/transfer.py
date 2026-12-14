from fit import *
from scipy.spatial import cKDTree
def reciprocal():
 l=np.deg2rad(x[:n]);a=np.deg2rad(y[:n])
 pts=np.c_[np.cos(a)*np.cos(l),np.cos(a)*np.sin(l),np.sin(a)]*6371008.8
 pairs=cKDTree(pts).query_pairs(2000,output_type='ndarray');i,j=pairs.T
 ok1=(t[j]-t[i]>=10/1440)&(t[j]-t[i]<=3/24)&(i>5)&(j<n-5)
 i,j=i[ok1],j[ok1]
 def stable(i):
  q=s[i[:,None]+np.arange(-3,4)]
  return (q.std(axis=1)<.45)&(abs(s[i])>3)&(abs(s[i])<7)
 m=stable(i)&stable(j)&((s[i]*s[j].conj()).real<-.5*abs(s[i])*abs(s[j]))
 i,j=i[m],j[m]
 d=Geod(ellps='WGS84').inv(x[i],y[i],x[j],y[j])[2]
 rows=[];taken=[]
 for k in np.argsort(d):
  l,r=i[k],j[k]
  if d[k]>2000 or any(min(abs(l-j0),abs(r-j0))<15 for j0 in taken):continue
  left=np.arange(l-2,l+3);right=np.arange(r-2,r+3)
  use=ok[left].all(axis=0)&ok[right].all(axis=0)&np.all(z[left]==z[right],axis=0)&np.all(z[left]==z[l],axis=0)
  if sum(use)<4:continue
  taken.extend([l,r]);ds=s[right].mean()-s[left].mean();do=u[right][:,use].mean()-u[left][:,use].mean()
  rows.append([l+1711961,r+1711961,date(l),date(r),d[k],(t[r]-t[l])*1440,sum(use),ds.real,ds.imag,do.real,do.imag])
 with open('crossings.csv','w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('i j utc_i utc_j distance_m gap_min levels ds_N ds_E do_N do_E'.split());w.writerows(rows)
 print('reciprocal',len(rows))
 return rows
def run():
 rng=np.random.default_rng(347)
 rows=paired(7,3,52,532)
 idx,h,D,O,*_=map(np.array,zip(*rows))
 beta=fit(D,O)
 assert len(rows)==55
 print('K',1-beta,abs(1-beta),np.rad2deg(np.angle(1-beta)))
 cp=reciprocal()
 table=[]
 def score(key,a,b,coeff):
  if not len(a):return
  k=fit(a,b);cor=(b-coeff*a)/(1-coeff)
  table.append([key,len(a),k.real,k.imag,np.mean(abs(b)),np.mean(abs(cor)),sum(abs(cor)<abs(b))])
 if cp:
  a,b,c,d=np.array([r[-4:]for r in cp]).T
  score('cross_all',a+1j*b,c+1j*d,beta)
  m=np.array([min(abs(idx-(r[0]-1711961)))>12 and min(abs(idx-(r[1]-1711961)))>12 for r in cp])
  score('cross_unshared',(a+1j*b)[m],(c+1j*d)[m],beta)
  for radius in [250,2000]:
   filtered=[r for r in cp if r[4]<=radius]
   fits=[]
   for row in filtered:
    j0=row[0]-1711961; j1=row[1]-1711961
    # Hold out all days represented by the new reciprocal pair and a day either side.
    m=(abs(h-t[j0])>1.5)&(abs(h-t[j1])>1.5)
    assert min(abs(idx[m]-j0))>12 and min(abs(idx[m]-j1))>12
    fits.append(fit(D[m],O[m]))
   a,b,c,d=np.array([r[-4:]for r in filtered]).T
   score('cross_withheld_'+str(radius),a+1j*b,c+1j*d,np.array(fits))
 test=h>=day('2014-11-20')
 for label,m in [('early',~test),('late',test)]:score(label,D[m],O[m],fit(D[~m],O[~m]))
 days=h.astype(int)
 jack=np.array([fit(D[days!=d],O[days!=d])for d in days])
 score('day_out',D,O,jack)
 ref=1-1.039476*np.exp(1j*np.deg2rad(1.888464))
 score('model_calibration',D,O,ref)
 for month in [False,True]:
  m=(h>=day('2014-11-20'))==month
  print('window',m.sum(),fit(D[m],O[m]))
 # Permute whole-day orientations, preserve dependence of all within-day events.
 _,ih=np.unique(days,return_inverse=True)
 R=np.exp(1j*rng.uniform(-np.pi,np.pi,(8192,ih.max()+1)))[:,ih]
 noise=O*R
 planted=rng.uniform(-.05,.05,(2,8192))
 b=planted[0]+1j*planted[1]
 fitnull=fit(D,noise);recovered=fit(D,b[:,None]*D+noise)
 assert np.max(abs(recovered-fitnull-b))<1e-12
 print('median and 95 percent error, <0.01, null >=real',np.quantile(abs(recovered-b),[.5,.95]),np.sum(abs(recovered-b)<.01),sum(abs(fitnull)>=abs(beta)))
 # Disjoint-day cross validation and separate velocity cut, excludes transfer near turns.
 with open('scores.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('sample n fitted_N fitted_E raw_mae calibrated_mae improved'.split());w.writerows(table)
 a=[i for i in csv.DictReader(open('../../flapshipref/src/paired.csv')) if i['common']=='1']
 ix=np.array([int(r['idx'])-1711961 for r in a]);p=np.array([float(r['N'])+1j*float(r['E'])for r in a])
 loc=np.array([r['local']=='1'for r in a]);obs=u[ix,0]
 assert min(ix)>=n and np.all(ok[ix,0])
 out=[]
 for lag in [1,2,4,8]:
  ii=ix-lag;jj=np.minimum(ix+lag,len(t)-1)
  az,_,d=Geod(ellps='WGS84').inv(x[ii],y[ii],x[jj],y[jj])
  vel=d/((t[jj]-t[ii])*86400)*np.exp(1j*np.deg2rad(az))
  if lag==1:assert max(abs(vel-s[ix]))<1e-10
  for coeff,name in [(0,'none'),(beta,'all'),(fit(D[test],O[test]),'late'),(fit(D[~test],O[~test]),'early'),(ref,'model_fitted')]:
   o=(obs-coeff*vel)/(1-coeff)
   for label,m in [('near',loc),('away',~loc)]:
    e=o[m]-p[m];out.append([lag,name,label,sum(m),o[m].imag.mean(),o[m].real.mean(),e.imag.mean(),e.real.mean(),abs(e).mean(),np.sum((o[m].imag*p[m].imag)>0)])
 with open('transfer.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('lag fit region n east north error_e error_n mae agree_e'.split());w.writerows(out)
if __name__=='__main__':run()
