from compare import *
from scipy.ndimage import distance_transform_edt as edt,maximum_filter
def grids():
 core=next(g for name,g in shp('posterior_runs') if name=='core')
 top=[g for name,g in shp('posterior_runs') if name=='top']
 oi={k:g for k,g in shp('oi_coverage')}
 later=s.union_all([g for k,g in oi.items() if k.startswith('oi2025p')]+[oi['oi2018']])
 rd=[Raster(i,3) for i in range(4)]
 rows=[]
 for key in ['W','C','E']:
  x,y=targets[key]
  t=pyproj.Transformer.from_crs(f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',4326,always_xy=True)
  v=np.arange(-20000,20001,40)
  X,Y=t.transform(*np.meshgrid(v,v))
  C=s.contains_xy(core,X,Y)
  L=s.contains_xy(later,X,Y)
  G=np.logical_or.reduce([valid(r.sample(X,Y),i) for i,r in enumerate(rd)])
  dg,dl=(edt(z==0)*.04 for z in [G,L])
  if not L.any():dl=np.full_like(dg,30.)
  votes=sum(s.contains_xy(g,X,Y).astype(int) for g in top)
  mask=(abs(v[:,None])<=10000)&(abs(v[None,:])<=10000)
  for n in (12,14,16):
   allowed=(votes>=n)&mask
   if n==12:assert np.array_equal(allowed,C&mask)
   if not allowed.any():continue
   val=np.where(allowed,np.minimum(dg,dl),-1)
   a,b=np.unravel_index(np.argmax(val),val.shape)
   row={'region':key,'threshold':n,'lon':round(X[a,b],5),'lat':round(Y[a,b],5),'votes':votes[a,b],
    'km_GA':round(dg[a,b],3),'km_OI_capped10':round(min(dl[a,b],10),3),'km_min':round(min(dg[a,b],dl[a,b]),3),
    **{f'area{q}km':round(np.sum(val>q)*.04**2,3) for q in [0,2,3,4,5]}}
   print(row,flush=True);rows.append(row)
 with open('sweep.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
if __name__=='__main__':grids()
