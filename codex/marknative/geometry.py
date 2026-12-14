"""Independent exact-side local square sensitivity at the 125 stored centers."""
from early import *
import csv
from pyproj import Geod
G=Geod(ellps='WGS84')
def square(u,v):
 lon,lat=grid[u,v]
 a=G.inv(*grid[u-1,v],*grid[u+1,v])[0]
 q=[G.fwd(lon,lat,a+k,1852*2**.5)[:2] for k in (45,135,225,315)]
 return Polygon(q)
def save(name,rows):
 with open(name,'w')as f:
  o=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
  o.writeheader()
  o.writerows(rows)
data=[];summ=[]
for i,j in blocks:
 subset=[]
 for row in csv.DictReader(open('cells.csv')):
  if (int(row['i']),int(row['j']))!=(i,j):continue
  u,v=int(row['u']),int(row['v'])
  p=square(u,v)
  z,m,w=sample(gp,p)
  area=abs(G.geometry_area_perimeter(p)[0])/1e6
  assert abs(area-(3.704**2))<.0001
  sq=((z[m]>0)&(z[m]!=256)).mean()
  data.append(dict(i=i,j=j,u=u,v=v,gp_area=row['gp_area'],square_fraction=sq,difference=sq-float(row['gp_area'])))
  subset.append({**{k:float(v) for k,v in row.items()},'square_fraction':sq})
 a={k:np.array([row[k]for row in subset])for k in subset[0]}
 zero=a['mosaic_frac']==0
 m={k:a[k].mean() for k in ('mosaic_frac','gp_area','square_fraction','all_40m','gp_native_plus_other_40m','has_bathy','phase1_depth_area','phase1_backscatter_area')}
 result=dict(i=i,j=j,**m,zero_count=zero.sum(),zero_actual50=(zero&(a['gp_area']>.5)).sum(),zero_actual90=(zero&(a['gp_area']>.9)).sum(),gp_km2=(a['area_km2']*a['gp_area']).sum(),gp_km2_in_zero=(a['area_km2']*a['gp_area']*zero).sum(),area_km2=a['area_km2'].sum(),native_pixels=a['gp_pixels'].sum(),visible=a['gp_visible_count'].sum(),max_geometry_change=abs(a['gp_area']-a['square_fraction']).max())
 summ.append(result)
 assert len(subset)==25
save('geometry.csv',data);save('summary.csv',summ)
