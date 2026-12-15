"""Fine sampling around map symbols, counterfactual registrations and regional hole diagnostics."""
from compare import *
from itertools import combinations
def local(src,x,y,reach):
 sx=geo.inv(x,y,x+.01,y)[2]/.01;sy=geo.inv(x,y,x,y+.01)[2]/.01
 t=np.arange(-reach,reach+1,5)
 X=x+t/sx;Y=y-t/sy
 a=np.zeros((len(Y),len(X)),np.uint8)
 for i,tiles0 in enumerate(src):
  for left,top,dx,dy,v in tiles0:
   if top<Y[-1] or top-dy*v.shape[0]>=Y[0] or left>X[-1] or left+dx*v.shape[1]<=X[0]:continue
   x0,x1=np.searchsorted(X,[left,left+dx*v.shape[1]])
   y0,y1=np.searchsorted(-Y,[-top,v.shape[0]*dy-top])
   ix=np.floor((X[x0:x1]-left)/dx).astype(int)
   iy=np.floor((top-Y[y0:y1])/dy).astype(int)
   a[y0:y1,x0:x1]|=v[np.ix_(iy,ix)].astype(np.uint8)<<i
 return t,X,Y,a
def refine():
 src=[list(tiles(i,False)) for i in range(4)]
 ov=[list(tiles(i,True)) for i in range(4)]
 rows=[];diag=[];match=[];excerpts={}
 for r in points()+[dict(kind='core',id='core',lon=94.66,lat=-33.38),dict(kind='control',id='GP038',lon=94.802217,lat=-33.692871)]:
  x=r['lon'];y=r['lat']
  reach=1500 if r['id']!='core' else 6000
  t,X,Y,a=local(src,x,y,reach)
  _,_,_,b=local(ov,x,y,reach)
  if r['id'] in ['new5','new6','new3','LPD11','shadow1','core','GP038']:excerpts[r['id']]=a
  grid=t[None,:]**2+t[:,None]**2
  ann=[]
  for layer,v in [('native',a>0),('gpdt',(a&10)>0),('overview',b>0)]:
   row=dict(id=r['id'],layer=layer,center=int(v[len(t)//2,len(t)//2]),nearestM=round(np.sqrt(np.min(grid[v])),1) if v.any() else '',blankM=round(np.sqrt(np.min(grid[~v])),1) if not v.all() else '')
   for radius in [100,200,500]:
    row['pct'+str(radius)]=round(v[grid<=radius**2].mean()*100,3)
   rows.append(row)
  if r['kind'] in ['new','shadow','LPD']:
   for s in [100,200,1000]:
    vals=[]
    for theta in np.arange(0,360,45):
     m=(t[None,:]-s*np.cos(np.deg2rad(theta)))**2+(t[:,None]-s*np.sin(np.deg2rad(theta)))**2<=100**2
     vals.append(100*(a[m]>0).mean())
    diag.append(dict(id=r['id'],shift=s,unshifted=round(100*(a[grid<=100**2]>0).mean(),3),min=round(min(vals),3),max=round(max(vals),3),mean=round(np.mean(vals),3)))
  if r['id']=='core':
   # Test distance to earlier local support and two envelopes. All polygons approximate.
   m=(abs(X-x)<.02)&(abs(Y[:,None]-y)<.02)
   for k in ['early','review','model_early','oi18','model_oi18']:
    g=features()[k];v=raster(g,X,Y)
    q=grid[(v!=g.contains(sh.Point(x,y)))]
    match.append(dict(layer=k,center=int(g.contains(sh.Point(x,y))),edge_m=round(np.sqrt(q.min()),1) if len(q) else '',pct_cell=round(100*v[m].mean(),3)))
 save('fine',rows);save('shifts',diag);save('cell',match)
 np.savez_compressed('local.npz',**excerpts)
def holes():
 X,Y,aa,img=grids()
 ext=abs(X[None,:]-cx)<span(Y,40)[:,None]
 out=[];leaders=[]
 for name,bit in [('all',15),('gpdt',10)]:
  # A zero component in contact with the outside of the circle is excluded.
  blank=(img&bit)==0;blank[~ext]=True
  for diag in [1,2]:
   lab,n=nd.label(blank,nd.generate_binary_structure(2,diag))
   external=lab[0,0]
   count=np.bincount(lab.ravel())
   allarea=0.;largearea=0.;squares=0.;nlarge=0;nclosed=0;nsquares=0
   for j,b in enumerate(nd.find_objects(lab),1):
    if j==external:continue
    m=lab[b]==j;dy,dx=m.shape;a=aa[b[0]]@np.count_nonzero(m,axis=1)
    allarea+=a;nclosed+=1
    if max(dx,dy)<=5:continue
    nlarge+=1;largearea+=a
    sq=bool(nd.binary_erosion(m,np.ones((5,5))).any())
    if sq:nsquares+=1;squares+=a
    if a<.02:continue
    rr,cc=np.nonzero(m);lon=X[b[1]][cc].mean();lat=Y[b[0]][rr].mean()
    leaders.append(dict(layer=name,connect=diag*4,lon=round(lon,6),lat=round(lat,6),area=round(a,4),east_m=dx*20,north_m=dy*20,square=int(sq)))
   out.append(dict(layer=name,connect=diag*4,nclosed=nclosed,km2=round(allarea,4),nspan=nlarge,km2span=round(largearea,4),nsquare=nsquares,km2square=round(squares,4)))
   del lab
 save('holes',out);save('largest',sorted(leaders,key=lambda r:-r['area']))
def contacts():
 rows=[]
 cases=[p for p in points() if p['kind']=='possible_manmade']
 for p,q in combinations(cases,2):
  d=geo.inv(p['lon'],p['lat'],q['lon'],q['lat'])[2]
  rows.append(dict(one=p['id'],two=q['id'],image_px=round(np.hypot(p['u']-q['u'],p['v']-q['v']),2),km=round(d/1000,3),nm=round(d/1852,3),upper_if_2km_each=round((d+4000)/1852,3)))
 save('separation',rows)
if __name__=='__main__':contacts();refine();holes()
