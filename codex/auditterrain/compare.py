import numpy as np, json, shapely as sh, csv
from pyproj import Transformer

def table(name,entries):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,list(entries[0]));w.writeheader();w.writerows(entries)
d=dict(np.load('grid.npz'))
t=Transformer.from_crs(4326,'+proj=aeqd +lat_0=-32 +lon_0=96 +ellps=WGS84 +units=km',always_xy=True)
px=sh.points(*t.transform(d['lon'],d['lat']))
shapes={n:sh.from_geojson(g)for n,g in json.load(open('local.json')).items()}
for n,s in shapes.items():
 inn=sh.contains_xy(s,d['lon'],d['lat'])
 d[n]=np.where(inn,1,-1)*sh.distance(px,sh.transform(s,t.transform,interleaved=False).boundary)
assert np.all((d['outline']>0)==d['kml'])
x=d['offset'];y=d['arc'];core=x%2==0;valid=np.isfinite(d['pod'])
T=d['trace'];K=d['kml'];V=d['site']>0
summary=[]
for name,a in [('all',core),('inner',core&(abs(x)<=20)),('west',core&(x<-20)),('east',core&(x>20)),('claimed', (x>=-22)&(x<=38)), ('outer_e',x>=39),('nominally_out',core&~K),('nominally_in',core&K)]:
 r=dict(name=name,n=sum(a),terrain=sum(a&valid),KML=sum(a&K),site=sum(a&V),trace=sum(a&(T>0)),trace_only=sum(a&(T>0)&~K),outline_only=sum(a&K&(T<0)),deep_inside=sum(a&(T>2)),far_out=sum(a&(T< -2)),lat_out=sum(a&((d['lat']< -32.2)|(d['lat']> -31.8))))
 for theta in [10,15,20]:
  p=.90*np.exp(-(d['slope_deg']/theta)**2-(d['sigma_z_m']/150)**2)
  r['below'+str(theta)]=sum(a&(p<.5))
 print(*r.values())
 summary.append(r)
for rec,q in zip(summary,json.load(open('reference.json')).values()):
 assert q['n_points']==rec['terrain'] and q['frac_in_oi_2018']==round(float(rec['KML']/rec['n']),4)
 assert q['frac_pod_lt_050']==round(float(rec['below15']/rec['terrain']),4)
table('groups',summary)
table('positions',[{n:(round(float(s[i]),7) if np.isfinite(s[i]) else '')for n,s in d.items()}for i in range(len(x))])
for a in [core&(abs(x)<=20),core&(x==0),core&K&(d['pod']<.5)]:
 i=np.argmax(np.where(a,d['slope_deg'],-1))
 print('sample',[(k,round(float(d[k][i]),4))for k in ['arc','offset','lat','lon','slope_deg','outline','site','trace']], 'total',a.sum(),(a&(T>0)).sum(),'mindist',T[a].min())
print('inside-by-shift')
for delta in [-2,-1,0,1,2]:print(delta,*[sum(m&(T>delta))for m in [core,core&(abs(x)<=20),core&~K,core&K]])
p=dict(np.load('panels.npz'))
for rad in (15,30,50):
 green=np.stack([p[f'green{i}_{rad}'] for i in (1,2,3)])
 a=green.any(0)
 print(rad,*[sum(a&m)for m in [core,core&(abs(x)<=20),core&(abs(x)<=20)&(T<0),core&(T< -2),x>=39,core&K&(d['pod']<.5)]])

 for m in [core&(abs(x)<=20),core&(x==0)]:
  i=np.argmax(np.where(m,d['slope_deg'],-1))
  print(x[i],green[:,i])
 d['green'+str(rad)]=a
table('positions',[{n:(round(float(s[i]),7) if np.isfinite(s[i]) else '')for n,s in d.items()}for i in range(len(x))])
