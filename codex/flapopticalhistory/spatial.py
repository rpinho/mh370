from ranking import *
data=analyze()
M=np.arange(48)[:,None]//12*4+np.arange(120)[None,:]//30
rows=[];separate=[]
def diagnostic(v):
 return str(round(float(rank(v)[target]),2))+'/'+str(sum(np.isfinite(v)))
for b in ('Kd_490','adg_443'):
 a=np.array([[data[f'{i}{d:03}_{b}'] for d in dates] for i in years])
 raw_mean=np.array([[avg(x) for x in y] for y in a])
 m,p,q=paired(a[target][3],a[years==2022][0][3])
 print(b,'2022 partial 089',m,p,q)
 a[years==2022,3:]=np.nan
 u=np.array([[avg(x) for x in y] for y in a])
 omission=np.array([[[avg(np.where(M==i,np.nan,x)) for i in range(16)] for x in y] for y in a])
 only=np.array([[[avg(np.where(M==i,x,np.nan)) for i in range(16)] for x in y] for y in a])
 win=np.array([[avg(np.clip(x,*np.nanquantile(x,[.05,.95]))) if np.isfinite(x).any() else np.nan for x in y] for y in a])
 fixed=np.isfinite(a[target]).all(0)
 print(b,'all five visible in 2014',fixed.sum(),W[fixed].sum()/W.sum())
 fixedmeans=np.array([[avg(np.where(fixed,x,np.nan)) for x in y] for y in a])
 for j in range(6):
  idx=[j] if j<5 else range(5);k=dates[j] if j<5 else 'five'
  f=lambda z:z[:,idx].mean(1)
  v=f(u);o=f(omission);q=f(only)
  eligible=np.isfinite(v)
  m=np.isfinite(a[eligible][:,idx]).all(0)
  allvalid=[r.sum() for r in m]
  z=np.array([[avg(np.where(r,x,np.nan)) for x,r in zip(y[idx],m)] for y in a]).mean(1)
  best=np.nanargmax(np.where(years==2014,np.nan,v))
  strict=np.where(years<=2020,v,np.nan)
  nonleap=np.where(years%4,v,np.nan)
  dropped=[rank(e)[target] for e in o.T]
  quadrants=[rank(e)[target] for e in q.T]
  rows.append(dict(band=b,doy=k,raw=diagnostic(v),partial=diagnostic(f(raw_mean)),strict=diagnostic(strict),nonleap=diagnostic(nonleap),runner_year=years[best],runner=v[best],over_runner_pct=(v[target]/v[best]-1)*100,common_pixels=' '.join(map(str,allvalid)),all_match=diagnostic(z),fixed=diagnostic(f(fixedmeans)),winsor=diagnostic(f(win)),omission_worst=np.nanmax(dropped),block_wins=sum(x==1 for x in quadrants),block_n=sum(np.isfinite(quadrants))))
  for i in range(16):
   separate.append(dict(band=b,doy=k,block=i,omitted=diagnostic(o[:,i]),only=diagnostic(q[:,i])))
output('spatial',rows);output('blocks',separate)
