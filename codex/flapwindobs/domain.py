import numpy as np,csv
with open('domain.csv','w')as f:
 c=csv.writer(f,lineterminator='\n')
 c.writerow('month region footprint field count mean_east_ms mean_north_ms days10 days50 days90'.split())
 for m in range(3,7):
  a=np.load(f'2014{m:02d}.npz')
  for region,mask in [('domain',True),('southern',a['lat'][:,None]<=-30),('northern',a['lat'][:,None]>-30)]:
   for field in ('','dry_','any_'):
    for cover in (field,''):
     ii=mask&np.isfinite(a[cover+'u'])&np.isfinite(a[field+'u'])
     wt=np.where(ii,np.cos(np.deg2rad(a['lat'][:,None])),0)
     c.writerow([m,region,cover or 'strict',field or 'strict',ii.sum(),*[f'{np.average(np.nan_to_num(a[field+k]),weights=wt):.4f}'for k in 'uv'],*np.percentile(a[field+'days'][ii],[10,50,90])])
     if field=='':break
