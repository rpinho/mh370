from raster import Raster
import numpy as np,shapely as s,pyproj,json,csv
from pathlib import Path
M=Path('../mh370')
targets={'W':(91.25,-35.68),'W1':(91.22,-35.68),'W2':(91.27,-35.68),'C':(92.34,-35.94),'E':(92.78,-35.61)}
layers=['AUV','DeepTow','DHJ','GoPhoenix']
geod=pyproj.Geod(ellps='WGS84')
def shp(name):
 return [(f['properties']['layer'],s.geometry.shape(f['geometry'])) for f in json.loads((M/(name+'.geojson')).read_text())['features']]
def valid(z,i):
 return (z>0)&(z!=256)
def main():
 prior=s.union_all([g for _,g in shp('atsb_coverage')])
 oi={k:g for k,g in shp('oi_coverage')}
 oi18=oi['oi2018'];oi25=s.union_all([g for k,g in oi.items() if k.startswith('oi2025p')])
 print(oi.keys())
 dt=s.geometry.shape(json.loads(Path('dt.geojson').read_text())['features'][0]['geometry'])
 rd=[Raster(i,3) for i in range(4)]
 pts=[]
 for k,(x,y) in targets.items():
  print(k,x,y)
  tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True)
  def dist(g):return s.transform(g,tr.transform,interleaved=False).distance(s.Point(0,0))/1000
  row=dict(target=k,lon=x,lat=y,votes=sum(g.contains(s.Point(x,y)) for key,g in shp('posterior_runs') if key=='top'),prior_ATSB=dist(prior),WFS_DeepTow=dist(dt),OI18=dist(oi18),OI25=dist(oi25))
  for i,r in enumerate(rd):
   j,l=r.xy(x,y); j0=max(0,j-500);j1=min(r.w,j+501);l0=max(0,l-500);l1=min(r.h,l+501)
   if j0>=j1 or l0>=l1:continue
   u=r.left+(np.arange(j0,j1)+.5)*r.dx
   v=r.top-(np.arange(l0,l1)+.5)*r.dy
   X,Y=np.meshgrid(u,v)
   mask=valid(r.sample(X,Y),i)
   if mask.any():
    xx,yy=X[mask],Y[mask]
    d=geod.inv(np.full_like(xx,x),np.full_like(yy,y),xx,yy)[2]/1000
    row[layers[i]]=d.min()
    for km in [1,2,3,5]:
     row[layers[i]+'_'+str(km)+'km_pct']=100*(d<=km).sum()*r.dx*r.dy*111*111*np.cos(np.deg2rad(y))/(np.pi*km**2)
  row['min_sonar']=min(row.get(j,np.inf) for j in layers)
  row['min_all']=min(row['min_sonar'],row['OI18'],row['OI25'])
  row={a:round(float(b),4) if a!='target' else b for a,b in row.items()}
  print(row,flush=True);pts.append(row)
 with open('compare.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in pts for k in r)))
  w.writeheader();w.writerows(pts)
if __name__=='__main__':main()
