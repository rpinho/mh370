import numpy as np,json,csv
from pyproj import Geod
G=Geod(ellps='WGS84')
def point(a,y=-32.):
 b=a['r']<=a['dist']
 assert np.all(np.diff(a['lats'][b])<0)
 ii=np.argmin(abs(a['lats'][b]-y))
 return [float(np.interp(y,a['lats'][b][::-1],a[k][b][::-1]))for k in ['lons','zb']]
def sill(a):
 b=(a['r']>50000)&(a['r']<a['dist']-45000)
 i=np.argmin(np.where(b,a['zb'],np.inf))
 return [float(a[k][i])for k in ['lats','lons','zb']]
def coords(a):
 s=json.load(open('stations.json'))['HA08S'];return G.fwd(s['lon'],s['lat'],float(a['az']),float(a['dist']))[:2]
e=np.load('HA08S_v2.npz');print(point(e),sill(e),coords(e),e['az'])
rows=[]
for name in ['arc_-32.25_-40_HA08S','arc_-32.25_+0_HA08S','agy_FB32.2_HA08S','agy_FA35.6_HA08S','agy_FA35.7_HA08S']:
 t=np.load(name+'.npz');y=max(-32.,coords(t)[1]);x,h=point(t,y);x0,h0=point(e,y)
 dd=G.inv(x,y,x0,y)[2]/1e3
 lon,lat=coords(t)
 j=np.argmin(G.inv(e['lons'],e['lats'],np.full(len(e['r']),lon),np.full(len(e['r']),lat))[2])
 row=dict(path=name,azimuth=float(t['az']),angle_diff=float(e['az']-t['az']),latitude=y,lon=x,control_lon=x0,sep_km=dd,depth=h,control_depth=h0,distance_to_control_path_km=G.inv(lon,lat,e['lons'][j],e['lats'][j])[2]/1e3)
 rows.append(row)
with open('geometry.csv','w')as f:
 w=csv.DictWriter(f,list(row));w.writeheader();w.writerows(rows)
