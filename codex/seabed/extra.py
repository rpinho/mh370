from conservative import *
extra={'N1':(92.70611,-34.80409),'N2':(92.92167,-34.64136),'S1':(92.63167,-35.71136),'W3':(91.26278,-35.69864)}
if __name__=='__main__':
 pts=dict(targets,**extra)
 for row in csv.DictReader(open('global.csv')):
  if row['oi_extra_km']=='0' and int(row['rank'])<=5:
   pts['rank'+row['rank']]=(float(row['lon']),float(row['lat']))
 rs=[Raster(i,3) for i in range(4)];native=[Raster(i,0) for i in range(4)]
 gs=[wfs(k) for k in ['dt','dh','ph']]
 rows=[]
 for name,(x,y) in pts.items():
  tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lon_0={x} +lat_0={y} +datum=WGS84 +units=m',always_xy=True)
  row={'name':name,'x':x,'y':y}
  for i,k in enumerate(layers):
   r=native[i];j,l=r.xy(x,y)
   row[k]=rs[i].sample(np.array([x]),np.array([y]))[0]
   row[k+'_bytes']=int(r.p[325][(l//512)*r.cols+j//512]) if 0<=j<r.w and 0<=l<r.h else None
  for k,g in zip(['dt','dh','ph'],gs):
   row[k+'_wfs_km']=round(s.transform(g,tr.transform,interleaved=False).distance(s.Point(0,0))/1000,4)
  rows.append(row)
 with open('extra.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
