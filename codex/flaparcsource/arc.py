from quick import *
from scipy.optimize import brentq
from pyproj import Transformer
from pathlib import Path
import csv,pymupdf as pdf,re
import shapely as sh
def load(k):return json.loads(Path('raw/'+k+'.json').read_text())
def save(k,a):
 with open(k+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=list(a[0]),lineterminator='\n');w.writeheader()
  for r in a:w.writerow({j:round(v,9)if isinstance(v,(np.floating,float))else v for j,v in r.items()})
def assert_data():
 q=load('item');item='4c94d33cfc144f7d8b78943dee56e29b'
 assert q['id']==load('layer')['serviceItemId']==load('service')['serviceItemId']==item
 assert q['owner']=='geoscienceaustralia' and q['orgId']==load('org')['id'] and load('org')['name']=='Geoscience Australia'
 assert 'indicative only' in q['description'] and '20 degrees south to latitude 39 degrees south' in q['description']
 assert '40,000 feet above sea level' in D['features'][0]['attributes']['Caption_ENG'] and '0019 UTC on 08 March 2014'in D['features'][0]['attributes']['Caption_ENG']
 assert D['spatialReference']['wkid']==4326 and load('geo')['crs']['properties']['name']=='EPSG:4326'
 assert len(D['features'])==1 and len(D['features'][0]['geometry']['paths'])==1
 assert np.array_equal(W,np.array(load('geo')['features'][0]['geometry']['coordinates']))
 assert np.max(abs(W-np.array(load("precision")["features"][0]["geometry"]["paths"][0])))<1e-9

 assert W.shape==(200,2) and not D.get('exceededTransferLimit')
 sentence=' '.join(pdf.open('raw/operational.pdf')[73].get_text().split())
 assert 'ATSB reference 7th arc (40,000 ft)'in sentence
 d=pdf.open('raw/inmarsat.pdf')
 assert all(t in d[4].get_text()for t in ['−2368·8','4881·1','−3342·0','−495,679','10,000 m'])
 assert '18400' in d[6].get_text() and '4600' in d[6].get_text() and '00:19:29'in d[6].get_text()
 assert '23000' in d[2].get_text() and '49660'in d[2].get_text()
 assert all(t in d[9].get_text()for t in ['18177·5','38051·7','440·0','0·00160','−0·00151','−0·08188','18178·4','38050·8','390·5','0·00150','−0·00158','−0·08321'])
def valid(w):
 a,b=w.T
 assert np.isfinite(w).all() and np.all(np.diff(b)<0)
 assert -b[-1]>40 and -b[0]<25
 region=(b<=-24)&(b>=-41)
 assert region.sum()>25 and np.all(np.diff(a[region])<0)and a[region].min()>80 and a[region].max()<106
def test_sign():
 rng=np.random.default_rng(20140308);valid(W);n=0
 for i in range(3600):
  w=W.copy()
  k=i%6
  if k==0:w[:,1]*=-1
  if k==1:w=w[:,::-1]
  if k==2:w[:,0]*=-1
  if k==3:w=np.radians(w)
  if k==4:w=w[w[:,1]>-39.8]
  if k==5:
   j=rng.integers(1,len(w)-1);w[[j,j+1]]=w[[j+1,j]]
  try:valid(w)
  except AssertionError:n+=1
 assert n==3600
def methods(x,y,t):
 assert np.all(np.diff(x)>0)and min(t)>min(x)and max(t)<max(x)
 i=np.searchsorted(x,t)
 result={'linear':np.interp(t,x,y),'pchip':PchipInterpolator(x,y)(t),'cubic':CubicSpline(x,y,bc_type='natural')(t)}
 az,_,m=G.inv(y[i-1],-x[i-1],y[i],-x[i])
 def root(k,j):
  def at(f):return G.fwd(y[j-1],-x[j-1],az[k],m[k]*f)
  f=brentq(lambda v: at(v)[1]+t[k],0,1)
  return at(f)[0]
 result['geodesic']=np.array([root(k,j)for k,j in enumerate(i)])
 return result
def table():
 curves=methods(south,lon,grid)
 line=sh.LineString(W)
 xs=np.array([sh.intersection(sh.LineString([[80,-x],[106,-x]]),line).x for x in grid])
 assert np.max(abs(xs-L))<1e-9
 assert np.all(np.diff(xs)<0)
 rows=[]
 for k,(v,j)in enumerate(zip(grid,np.searchsorted(south,grid))):
  vals={name:w[k]for name,w in curves.items()}
  x=vals['linear'];rng=sorted(vals.values())
  rows.append(dict(lat_deg=-v,lon_east_deg=x,altitude_ft=40000,within_description=v<=39,vertex_0=j-1,vertex_1=j,lat_span_deg=south[j]-south[j-1],pchip_deg=vals['pchip'],spline_deg=vals['cubic'],geodesic_deg=vals['geodesic'],spread_m=G.inv(rng[0],-v,rng[-1],-v)[2]))
 save('grid',rows)
 save('vertices',[dict(index=i,lat_deg=y,lon_east_deg=x)for i,(x,y)in enumerate(W)if -41<=y<=-24])
 Path('grid.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=[dict(type='Feature',properties=r,geometry=dict(type='Point',coordinates=[r['lon_east_deg'],r['lat_deg']]))for r in rows]),default=lambda o:o.item(),indent=1)+'\n')
 loo=[]
 for j in np.flatnonzero((south>=25)&(south<=40)):
  q=methods(np.delete(south,j),np.delete(lon,j),np.array([south[j]]))
  loo.append(dict(lat_deg=-south[j],span=south[j+1]-south[j-1],**{name+'_abs_m':G.inv(lon[j],-south[j],float(v[0]),-south[j])[2]for name,v in q.items()}))
 save('withheld',loo)
 print('spread',max(r['spread_m']for r in rows),'LOO max',{k:max(r[k] for r in loo)for k in loo[0]})
def signals():
 rng=np.random.default_rng(24567)
 # Synthetic curves, with 0.5° native spacing and randomized phase. Each is a rotated circular cap.
 x=np.arange(23.,42.1,.5)[:,None]
 R=rng.uniform(43.,47.,3000)
 y0=rng.uniform(-1.,1.,3000)
 lon0=rng.uniform(61,68,3000)
 def signal(z):
  return lon0+np.degrees(np.arccos((np.cos(np.radians(R))-np.sin(np.radians(-z))*np.sin(np.radians(y0)))/(np.cos(np.radians(z))*np.cos(np.radians(y0)))))
 y=signal(x);t=rng.uniform(25,40,3000);truth=signal(t)
 # Compare candidate methods and a high-frequency perturbation invisible at all support points.
 lo=np.floor((t-x[0,0])*2).astype(int);j=np.arange(len(t));f=(t-x[lo,0])*2
 base=y[lo,j]*(1-f)+y[lo+1,j]*f
 assert np.max(abs(base-[np.interp(a,x[:,0],v)for a,v in zip(t,y.T)]))<1e-9
 rows=[]
 for name,est in [('linear',base),('pchip',PchipInterpolator(x[:,0],y)(t).diagonal().copy()),('spline',CubicSpline(x[:,0],y,bc_type='natural')(t).diagonal().copy())]:
  for wiggle in [0,.03]:
   q=truth+wiggle*np.sin(2*np.pi*t);res=np.abs(dx(q,est,-t))*1000
   rows.append(dict(name=name,n=len(t),wiggle_deg=wiggle,median_m=np.median(res),q95_m=np.percentile(res,95),max_m=max(res),fraction_within_1km=np.mean(res<1000)))
   if wiggle==0 and name=='spline':assert np.mean(res<1000)>.999
   if wiggle:assert np.mean(res<1000)<.5
 save('synthetic',rows)
if __name__=='__main__':assert_data();test_sign();signals();table()
