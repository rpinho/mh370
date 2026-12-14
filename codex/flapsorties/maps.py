from source import *
from scipy import ndimage as nd
import shapely as sh
from shapely.geometry import Polygon,box,mapping
from pyproj import Geod
earth=Geod(ellps='WGS84')
# X80, Y40 and pixels per degree; offsets are center-index, zero based.
G={78:(229.5,472,19.8625),79:(229.5,472,19.8625),84:(211.5,382,19.8625),94:(163.5,553.5,19.8625),98:(124,416,14.90),75:(30,510,15.75),89:(30,562.5,15.75)}
# Manually traced chart contours at native source resolution (pixel centers). Close minor text and hatching interruptions.
shapes={78:[(304.5,456.5),(368,377.5),(380,383.8),(361,409.5),(372.5,420),(319,486),(309,481)],
79:[(303,489),(333,472),(365,438),(413,410.5),(419,412),(423,415),(423,421),(429,423),(433,426),(434,432),(442,435),(443,442),(452,446),(454,453),(463,457),(465,464),(474,469),(475,475),(485,479),(486,484),(482,489),(393,539),(384,537),(380,532),(380,529),(365,532),(360,529),(359,524),(348,526),(341,524),(340,519),(329,520),(322,516),(322,510),(314,513),(307,511),(305,506)],
98:[(301.5,320.5),(308.5,311),(355.5,340.5),(349,351.8)]}
def xy(q,z):
 x0,y0,s=G[q]
 return np.array([80.,-40.])+(np.asarray(z)-[x0,y0])*np.array([1,-1])/s
def ll(q,z):
 x0,y0,s=G[q]
 return (np.asarray(z)-[80.,-40.])*np.array([1,-1])*s+[x0,y0]
def match(f,j):
 ref=img(f).mean(-1);r,s=G[f][:2];a,b=G[j][:2];sc=G[j][2]/G[f][2];z=img(j).mean(-1)
 out=[]
 for x in range(150,1080,40):
  for y in range(185,651,40):
   if x>=655 and y>=480:continue
   X=np.arange(-12,13)+x; Y=np.arange(-12,13)+y
   yg,xg=np.meshgrid((Y-s)*sc+b,(X-r)*sc+a,indexing='ij')
   if min(xg.min(),yg.min())<6 or yg.max()+6>=len(z)or xg.max()+6>=z.shape[1]:continue
   m=ref[Y[:,None],X];m=m-m.mean();ii,jj=np.mgrid[-3:4,-3:4]
   p=nd.map_coordinates(z,[yg+ii[...,None,None],xg+jj[...,None,None]],order=1)
   q=np.einsum('ijab,ab->ij',p,m)/(m.size*m.std()*np.maximum(1e-6,p.std((2,3))))
   i,u=np.unravel_index(q.argmax(),q.shape)
   if q.max()>.65:
    dx,dy=u-3,i-3
    loc=xy(f,[x,y]);other=xy(j,[(x-r)*sc+a+dx,(y-s)*sc+b+dy])
    out.append(dict(reference=j,x=x,y=y,offsetx=dx,offsety=dy,corr=q.max(),km=earth.inv(*loc,*other)[2]/1000,px=np.hypot(dx,dy)))
 return out
def register():
 rows=[];stats=[]
 for j in [75,89,84,94,98]:
  pts=match(78,j);rows+=pts
  km=np.array([p['km']for p in pts]);px=np.array([p['px']for p in pts])
  stats.append(dict(xref=j,n=len(pts),rms_km=np.sqrt(np.mean(km**2)),p95_km=np.quantile(km,.95),p95_px=np.quantile(px,.95),max=km.max()))
 save('registration',stats);save('landmarks',rows)
def check_masks():
 q0=Polygon(xy(78,shapes[78]));q1=Polygon(xy(79,shapes[79]))
 roi=q0.union(q1);out=[]
 for j,(x0,y0,x1,y1)in {78:(301,374,383,490),79:(295,406,488,544),84:(280,283,473,453),94:(235,453,426,625),98:(176,341,319,469)}.items():
  z=img(j);r,g,b=z[y0:y1,x0:x1,:].transpose(2,0,1)
  ys,xs=np.mgrid[y0:y1,x0:x1]
  L=xy(j,np.stack([xs,ys],axis=2))
  poly={78:q0,79:q1}.get(j,roi)
  mask=sh.intersects_xy(poly,L[:,:,0],L[:,:,1])
  for t in ([85,90,95] if j in [94,98]else[115,130,145]):
   if j in [94,98]:a=(r>t)&(r+70>b)
   elif j==84:a=(r>t)&((r>b+5)|(r>135))
   else:a=(r>t)&(r>b-5)&(g>t)&(b>65)&(g<235)
   shape=nd.binary_fill_holes(nd.binary_closing(a,iterations=2))
   labels,n=nd.label(shape);shape=labels==(1+np.argmax(np.bincount(labels.ravel())[1:]))
   edge=lambda r:r&~nd.binary_erosion(r)
   d=np.r_[nd.distance_transform_edt(~edge(mask))[edge(shape)],nd.distance_transform_edt(~edge(shape))[edge(mask)]]
   out.append(dict(xref=j,threshold=t,Jaccard=(shape&mask).sum()/(shape|mask).sum(),n_pred=mask.sum(),n_image=shape.sum(),boundary_q95_px=np.quantile(d,.95),boundary_q95_km=np.quantile(d,.95)*111.32/G[j][2]))
 save('masks',out)
def geometry():
 out=[];tests=[]
 for j,date,fig,label,area in [(78,'2014-03-18',11,'reported_area_searched',65938),(79,'2014-03-19',12,'reported_area_searched',320855),(98,None,17,'southern_lobe_only_cumulative_through_April_2',None)]:
  geom=sh.orient_polygons(Polygon(xy(j,shapes[j])))
  assert geom.is_valid
  a=abs(earth.geometry_area_perimeter(geom.segmentize(.02))[0])/1e6
  begin,end=(date,date)if date else('2014-03-28','2014-04-02')
  lo,la,hi,ha=geom.bounds
  props=dict(start=begin,end=end,figure=fig,source='AMSA via ATSB',kind=label,track=False,POD=None,area_km2=a,table_km2=area,margin_km=35)
  out.append(dict(type='Feature',geometry=mapping(geom),properties=props))
  tests.append(dict(**props,west=lo,south=la,east=hi,north=ha,intersect_km2=abs(earth.geometry_area_perimeter(geom.intersection(box(85,-41,100,-32)).segmentize(.02))[0])/1e6))
 Path('reported.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=out),indent=2)+'\n')
 save('footprints',tests)
if __name__=='__main__':register();check_masks();geometry()
