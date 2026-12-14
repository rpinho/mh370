import cv2 as cv,numpy as np,fitz,json,csv,shapely as sh
from pyproj import Transformer
def score(s,p,c):
 d=s!=p
 return [int(d.sum()),int((d&(c!=0)).sum()),int((d&((c>0)==s)&(c!=0)).sum()),int((d&((c>0)==p)&(c!=0)).sum()),int((d&s).sum()),int((d&p).sum()),int((d&s&(c==1)).sum()),int((d&s&(c==-1)).sum()),int((d&p&(c==1)).sum()),int((d&p&(c==-1)).sum())]
def controls():
 r=np.random.default_rng(31)
 for k in range(4096):
  s,p=r.integers(2,size=(2,256)).astype(bool)
  for t in [s,p]:
   c=2*t.astype(int)-1
   c[r.random(256)<.2]=0
   n,j,a,b,*_=score(s,p,c)
   assert (a==j if t is s else b==j) and j>20 and j<=n
   if t is s:
    _,j,a,b,*_=score(s,p,r.permutation(c))
    assert a<j and b<j
 print('synthetic 4096 site and progress pairs, 4096 scrambled')
controls()
def geometry(file,kind):
 f=json.load(open('raw/oi-2018-'+file+'.geojson'))
 a,=[sh.geometry.shape(z['geometry']) for z in f['features'] if z['properties']['kind']==kind and z['properties']['site']=='site-1']
 sh.prepare(a);return a
s=geometry('sites','site');p=geometry('coverage-traced','covered')
fit=json.load(open('raw/fit.json'))
x0,y0=92.4070625,-35.8235625
ae=Transformer.from_crs(4326,f'+proj=aeqd +lat_0={y0} +lon_0={x0} +ellps=WGS84 +units=km',always_xy=True)
def project(x,y):
 x=(x-350)/200;y=(y-400)/200
 return (np.column_stack((np.ones_like(x),x,y,x*x,x*y,y*y))@M)/[60,-60]+[78,-20]
with fitz.open('raw/oi19.pdf') as f:
 j=cv.imdecode(np.frombuffer(f.extract_image(69)['image'],np.uint8),1).astype(float)
y,x=np.mgrid[380:630,100:410].reshape(2,-1)
b,g,r=j[y,x].T
with open('edge.csv','w') as out:
 w=csv.writer(out,lineterminator='\n')
 w.writerow('calibration region tolerance shift_px azimuth disagreements readable site_progression_matches progress_matches site_only progress_only site_green site_grey progress_green progress_grey'.replace('site_progression','site').split())
 for mode in ['ETO','GMT']:
  M=np.array(fit[f"[2019, '{mode}']"])
  ll=project(x,y)
  d=np.hypot(*ae.transform(*ll.T))
  pt=d.argmin()
  print(mode,'nearest center',x[pt],y[pt],'distance km',round(d[pt],3),'pitch km',round(np.hypot(*np.subtract(ae.transform(*project(x[:1]+x[pt]-x[0]+1,y[:1]+y[pt]-y[0]).T),ae.transform(*ll[pt:pt+1].T)))[0],3))
  assert min(d[(x==x.min())|(x==x.max())|(y==y.min())|(y==y.max())])>175
  for t in [0,10,-10]:
   grey=(j[y,x].mean(1)>70-t)&(j[y,x].mean(1)<150+t)&(np.ptp(j[y,x],axis=1)<35+t)
   green=(g-r>55-t)&(g-b>15-t)&(g>90-t)&(g<180+t)
   c=green.astype(int)-grey.astype(int)
   print('tol',t,'color',c[pt],'non-green km',round(d[c<=0].min(),3),'grey km',round(d[c<0].min(),3))
   for shift in [0,1,2,4]:
    hits=[]
    for a in np.arange(0,360,22.5 if shift else 360):
     u=x+shift*np.cos(np.deg2rad(a));v=y+shift*np.sin(np.deg2rad(a))
     z=project(u,v)
     zs=sh.contains_xy(s,*z.T);zp=sh.contains_xy(p,*z.T)
     for label,mask in [('near',d<30),('annulus',(d>=30)&(d<=160))]:
      h=score(zs[mask],zp[mask],c[mask]);w.writerow([mode,label,t,shift,a,*h])
      if label=='annulus':hits.append(h[2]-h[3])
      if not shift:print(label,*h)
    if shift:print(shift,min(hits),max(hits))
