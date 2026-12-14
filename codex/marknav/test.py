from validate import *
import shapely as sh
from scipy.spatial import cKDTree
def sites():
 pts={r['index']:(float(r['longitude']),float(r['latitude']))for r in csv.DictReader(open('centroids.csv'))}
 pts.update({'12062':(92.67003282810256,-34.832348818234294),'A':(92.69278,-34.81045),'B':(92.70389,-34.81773),'Q':(93.20250324,-34.56129070)})
 return pts
def polygon():
 f=json.load(open('officialtrace.geojson'))['features'][0]
 assert f['properties']['site']=='site-1'
 return sh.transform(sh.geometry.shape(f['geometry']),lambda y:tran(y,'32746'))
def check():
 pts=sites()
 poly=polygon()
 meshes=json.load(open('registered.json'))
 P=tran(list(pts.values()),'32746')
 print('pt name trace km, 4 model site positions and nominal center color')
 pix=np.stack([reg(m,P)for m in map(np.asarray,meshes.values())])
 for i,k in enumerate(pts):
  x,y=np.rint(pix[0,i]).astype(int)
  assert roi[y,x] and unsafe[y,x]
  print(k,round(poly.distance(sh.Point(P[i])),3),np.round(pix[:,i],2).ravel(),img[y,x].astype(int))
 full=np.column_stack(np.where(roi)[::-1])
 rows=[];compare=[]
 for key,m in meshes.items():
  m=np.array(m);sc=abs(np.linalg.det(m[:2]))**-.5
  uv=reg(m,P)
  # green shading against Ministry trace
  loc=reg(reverse(m),full)
  inside=sh.contains_xy(poly,*loc.T)
  interior=sh.contains_xy(poly.buffer(-6),*loc.T);out=~sh.contains_xy(poly.buffer(6),*loc.T)
  for blur in [0,1]:
   a=ndi.gaussian_filter(img,(blur,blur,0)) if blur else img
   for tol in [25,40,55]:
    green,gray=color(a,tol)
    gd=green[roi];gy=gray[roi]
    val=[key,blur,tol,gd.sum(),gy.sum(),sum(gd&inside),sum(gy&inside),interior.sum(),sum(interior&gd),sum(interior&gy),out.sum(),sum(out&gd),sum(out&gy)]
    compare.append(val)
    dk=cKDTree(full[gd]).query(uv)[0]
    dx=cKDTree(full[~gy]).query(uv)[0]
    for i,k in enumerate(pts):
     x,y=np.rint(uv[i]).astype(int)
     d=dk[i];dp=dx[i];hit=green[y,x]
     assert np.isclose(np.linalg.norm(full[gd]-uv[i],axis=1).min(),d)
     rows.append([k,key,blur,tol,sc,*uv[i],int(hit),int(gray[y,x]),d,dp,d*sc,*[int(d>n) for n in [.5,1,2,3]]])
    if key=='etopatch' and tol==40:
     print('operator validation',val)
     print('green, nongray distances px by site',np.round(np.stack([dk,dx]),2))
 for i,k in enumerate(pts):
  q=np.array([r[7:] for r in rows if r[0]==k])
  print(k,'green count, gray count, min max green km, above 0.5/1/2/3 px',q[:,:2].sum(0),np.round([q[:,4].min(),q[:,4].max()],2),q[:,5:].sum(0))
 for path,data,header in [('sites',rows,'key,model,blur,tol,kmpp,x,y,green,gray,greenDistPx,nonGrayPx,greenKm,gt05,gt1,gt2,gt3'),('comparison',compare,'model,blur,tol,green,gray,inGreen,inGray,interior6,gIn6,aIn6,beyond6,gOut6,aOut6')]:
  with open(path+'.csv','w')as fp:
   fp.write(header+'\n');csv.writer(fp,lineterminator='\n').writerows(data)
if __name__=='__main__':check()
