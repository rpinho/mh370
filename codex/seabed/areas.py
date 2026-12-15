from globalcheck import *
g,l=(np.load(k) for k in ('dist.npz','dist_wfs.npz'))
assert all(np.all(g[x]==l[x]) for x in ['lon','lat','n','p','later'])
assert np.all(g['geo']>=l['geo'])
rows=[]
for k,name in [(g,'visible'),(l,'wfs')]:
 geod=pyproj.Geod(ellps='WGS84')
 areas=dict()
 for lat in np.unique(k['lat']):
  a=geod.polygon_area_perimeter([0,1/900,1/900,0],[lat-1/2200,lat-1/2200,lat+1/2200,lat+1/2200])[0]*1e-6
  areas[lat]=a
 z=np.array([areas[y] for y in k['lat']])
 assert abs(z.sum()-5237.30)<.02
 for extra in (0,2,5,10):
  rows.append([name,extra]+[round(z[(k['geo']>buffer)&(k['later']>buffer+extra)].sum(),1) for buffer in (0,3,5)])
with open('areas.csv','w') as f:
 w=csv.writer(f);w.writerow(['mask','oi_extra_km','outside_km2','over3km_km2','over5km_km2']);w.writerows(rows)
