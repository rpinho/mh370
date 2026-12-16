# Reconstruct aggregate constraints and solve both extrema with linear programming.
import csv
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import hstack,eye
p=np.load('master_posteriors_2d.npz')
z=np.load('grid_pods_cache.npz')
g=np.load('grid_2d_coverage_pod.npz')
rows=list(csv.DictReader(open('update.csv')))
n=960
eq=hstack((eye(n),eye(n)),format='csr')
maxerr=0
for row in rows:
 P=p['r'+row['regime']+'_prior'].ravel()
 sc=row['scenario'].split('_less_')
 def val(key):
  return z[key+sc[0]].ravel()-(z[key+sc[1]].ravel() if len(sc)>1 else 0.)
 delta=val('pod_eff_')-(0. if len(sc)>1 else g['pod_eff'].ravel())
 area=z['area_km2'].ravel()
 new=val('armada_new_km2_')/area
 old=val('armada_km2_')/area-new
 resid=(g['any_sonar_frac']-g['pod_eff']).ravel()
 unit=1e4
 bounds=np.column_stack([np.zeros(2*n),unit*.92*np.maximum(0,np.r_[new,np.minimum(old,resid)])])
 for sign,k in [(1.,'min_new'),(-1.,'max_new')]:
  res=linprog(sign*np.r_[P,np.zeros(n)]*unit,A_eq=eq,b_eq=unit*np.maximum(delta,0),bounds=bounds,method='highs')
  assert res.success,res.message
  err=abs(float(row[k])-sign*res.fun/(unit*unit))
  maxerr=max(err,maxerr)
  assert err<1e-10,err
for row in csv.DictReader(open('mass.csv')):
 s='r'+row['regime']
 a=p[s+'_prior'];b=p[s+'_post']
 cond=sum(b[i,j] for i,j in np.ndindex(a.shape)if min(p['off_edges'][j:j+2])>=-20 and max(p['off_edges'][j:j+2])<=20)
 miss=1-sum(a[i,j]*g['pod_eff'][i,j] for i,j in np.ndindex(a.shape))
 assert abs(float(row['miss20'])-cond*miss)<1e-12
 print(s,'miss40 / miss20 / conditional20',miss,miss*cond,cond)
print('LP extrema',len(rows)*2,'maximum absolute error',maxerr)
