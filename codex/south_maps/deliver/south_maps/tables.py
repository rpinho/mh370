from points import *
def rows(k):
 with open(k+'.csv') as f:return list(csv.DictReader(f))
def fetch(k,filter=lambda t:True):return {v['name']:v for v in rows(k) if filter(v)}
def main():
 p=fetch('center');m=fetch('masks');o=fetch('overview',lambda v:v['layer']=='DT');a=fetch('overview',lambda v:v['layer']=='AUV');t=fetch('terrain')
 out=[];d=[]
 for row in rows('southern_starts'):
  label=row['name'][-4:]
  s=label+'_first';e=label+'_landing'
  x1,y1=float(p[s]['lon']),float(p[s]['lat']);x2,y2=float(p[e]['lon']),float(p[e]['lat'])
  az,_,length=geo.inv(x1,y1,x2,y2)
  z=dict(burst_label=label,burst_lon=x1,burst_lat=y1,impact_lon=x2,impact_lat=y2,distance_km=round(length/1000,3),azimuth=round(az%360,1))
  for role,k in [('burst',s),('impact',e)]:
   z.update({role+'_insideDT_km':-float(m[k]['DeepTow']),role+'_insideOld_km':-float(m[k]['old']),role+'_site1km':m[k]['site1'],role+'_recentkm':m[k]['recent'],role+'_depthM':t[k]['depth'],role+'_relief1km':t[k]['relief1000'],role+'_DT5km':o[k]['positive5000'],role+'_AUV1km':a[k]['positive1000']})
  out.append(z)
 for r in rows('edges'):
  x=float(m[r['name']]['lon']);y=float(m[r['name']]['lat'])
  err=abs(geo.inv(x,y,float(r['lon']),float(r['lat']))[2]*.001-abs(float(r['km'])))
  assert err<.000501
 for item in rows('tracks')+rows('december'):
  x=float(m[item['name']]['lon']);y=float(m[item['name']]['lat'])
  tr=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',always_xy=True)
  b=np.array(tr.transform(float(item['lon']),float(item['lat'])));c=np.array(tr.transform(float(item['toLon']),float(item['toLat'])));v=c-b
  s=0 if v@v==0 else min(1,max(0,-(b@v)/(v@v)))
  assert abs(np.linalg.norm(b+s*v)*.001-float(item['km']))<.000501
 save('pairs',out)
if __name__=='__main__':main()
