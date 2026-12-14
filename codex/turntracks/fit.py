from plots import *
from scipy.ndimage import label
def checks():
 rng=np.random.default_rng(711)
 truth=np.array([[3,1,4],[-1,3,5]])
 for _ in range(4096):
  P=rng.uniform(-15,15,(12,2));Q=np.column_stack([P,np.ones(12)])@truth.T
  for kind in ['affine','similar']:
   A=model(P,kind)
   b=fit(A[:9],Q[:9])
   assert np.max(abs(A[9:]@b-Q[9:]))<1e-8
   assert np.max(abs(A[9:]@fit(A[:9],np.roll(Q[:9],1,axis=0))-Q[9:]))>1e-3
 print('4096 affine and similarity recoveries with scrambled controls')
checks()
def testpoints():
 p=[(q['row'],float(q['lon']),float(q['lat']))for q in csv.DictReader(open('survey.csv'))if int(q['row'])in [206,207,386,416,417]]
 p+=[(q['i']+'_'+q['duration'],float(q['lon']),float(q['lat']))for q in csv.DictReader(open('cells.csv'))if int(q['i'])in [0,132]and 93<=int(q['duration'])<=98]
 assert len(p)==17
 return p
pts=testpoints();ll=np.array([r[1:]for r in pts]);x,y=Transformer.from_crs(4326,3857,always_xy=True).transform(*ll.T)
uv=np.column_stack(((x-L)/1050,(T-y)/1050))
mask=depth[3::7,3::7].astype(bool)
s=gaussian_filter(mask.astype(float),1)>0.5
edge=np.argwhere(s&~binary_erosion(s))[:,::-1].astype(float)+.5
edge=edge[(edge[:,0]>8)&(edge[:,0]<920)&(edge[:,1]>50)&(edge[:,1]<900)]
dist=np.linalg.norm((edge-uv.mean(0))*0.83,axis=1)
keep=(dist>65)
assert np.all(np.linalg.norm((points[:8]-uv.mean(0))*.83,axis=1)>65)
# prepare nearest observed edges
def register(k,epsg,kind,threshold=190):
 im=np.asarray(Image.open('p'+str(k)+'.jpeg')).astype(float)
 m=im.mean(axis=-1)<threshold
 contour=m&~binary_erosion(m)
 p=np.argwhere(contour)[:,::-1]
 tree=cKDTree(p)
 proj=reference(edge,epsg)
 A=model(proj,kind)
 init=model(reference(points[:8],epsg),kind)
 b=fit(init,truth[k][:8])
 trained=keep&((A@b)[:,1]>40)&((A@b)[:,0]>14)&((A@b)[:,0]<574)
 for cut in [13,8,5,4,3,3,3]:
  for _ in range(7):
   w=A@b
   d,idx=tree.query(w)
   sel=(d<cut)&trained
   b=fit(A[sel],p[idx[sel]])
 av=np.linalg.norm((A[0]@b)-(model(proj[0:1]+[1,0],kind)@b)[0])
 if epsg==3857:
  av/=np.cos(np.deg2rad(ll[:,1].mean()))
  assert 1.4<1/av<2.0
 w=A@b
 hold=~keep
 d,idx=tree.query(w)
 pred=model(reference(uv,epsg),kind)@b
 return b,d,av,pred,tree,w,trained
def colors(k,loose=False):
 rgb=np.asarray(Image.open('p'+str(k)+'.jpeg')).astype(float)
 r,g,b=rgb.transpose(2,0,1)
 if k==801:
  t=25 if loose else 40
  red=(r-g>t)&(r-b>t);green=(g-r>t-12)&(g-b>t)
  m=red|green
 else:
  t=22 if loose else 35
  m=((r-b>t)&(g-b>t)&(g>155))|((b-r>t)&(b-g>t-8))|((r-g>t-6)&(b-g>t-6))
 m[:132,:173]=False;m[345:,375:]=False
 z,num=label(m,np.ones((3,3)));counts=np.bincount(z.ravel());counts[0]=0
 return counts[z]>=(2 if loose else 4)
out=[]
for k in [801,804]:
 for epsg,kind,threshold in [(32745,'similar',190),(32745,'affine',190),(32746,'similar',190),(32745,'similar',182),(32745,'similar',198),(3857,'affine',190)]:
  b,d,av,pred,tree,w,trained=register(k,epsg,kind,threshold)
  print(k,epsg,kind,threshold,'km/px',round(1/av,3),'train',np.quantile(d[trained],[.5,.9]).round(2),'holdout',sum(~keep),np.quantile(d[~keep],[.5,.9,.95,1]).round(2),'target',pred.mean(0).round(1))
  ink=[]
  for loose in [False,True]:
   yx=np.argwhere(colors(k,loose))[:,::-1]
   ink.append(cKDTree(yx).query(pred)[0]/av)
  if epsg==32745 and kind=='similar'and threshold==190:
   rng=np.random.default_rng(371)
   ang=rng.uniform(0,2*np.pi,4096)
   shift=np.column_stack([np.cos(ang),np.sin(ang)])*rng.uniform(5,20,(4096,1))
   pos=w[~keep]
   control=tree.query(pos[None]+shift[:,None])[0]
   print('shifted heldout at least as close',sum(np.median(control,1)<=np.median(d[~keep])))
  print('ink extrapolated km',[(round(float(z.min()),2),round(float(z.max()),2))for z in ink])
  for j,record in enumerate(pts):
   out.append([k,epsg,kind,threshold,record[0],*pred[j].round(3),round(1/av,3),round(np.quantile(d[~keep],.95)/av,3),round(ink[0][j],3),round(ink[1][j],3)])
with open('fit.csv','w')as f:
 a=csv.writer(f);a.writerow('plot epsg model intensity id x y km_px heldout95_km strict_km loose_km'.split());a.writerows(out)
from pyproj import Geod
g=Geod(ellps='WGS84')
coarse=np.load('checkmask.npz')
for k,index in [(801,1),(804,0)]:
 l,t,dx,dy,nx,ny=coarse['ref'+str(index)]
 mask=np.unpackbits(coarse['mask'+str(index)],axis=1)[:,:int(nx)]
 b,d,av,pred,tree,w,trained=register(k,32745,'similar')
 rng=np.random.default_rng(k)
 def project(lon,lat):
  v=np.array(Transformer.from_crs(4326,32745,always_xy=True).transform(lon,lat)).T*[1,-1]*.001
  return model(v,'similar')@b
 def randomclass(val):
  c=np.r_[0,np.cumsum((mask==val).sum(1))]
  ix=rng.choice(c[-1],4096,replace=False)
  i=np.searchsorted(c,ix,side="right")-1
  u=np.array([np.flatnonzero(mask[row]==val)[offset] for row,offset in zip(i,ix-c[i])])
  return project(l+(u+.5)*dx,t-(i+.5)*dy)
 present=randomclass(1);absent=randomclass(0)
 # distance to nearest mask center by geodesic after selecting local candidates
 # All omitted centers are over 43 km away, farther than observed minima.
 ys,xs=48.,48.
 j0,j1=int(((ll[:,0].min()-l)-xs/85)/dx),int(((ll[:,0].max()-l)+xs/85)/dx)
 i0,i1=int(((t-ll[:,1].max())-ys/110)/dy),int(((t-ll[:,1].min())+ys/110)/dy)
 assert 0<i0<i1<ny and 0<j0<j1<nx
 i,u=np.where(mask[i0:i1,j0:j1]==1)
 a=l+(u+j0+.5)*dx;c=t-(i+i0+.5)*dy
 x0,y0=ll.mean(0)
 U,V=Transformer.from_crs(4326,32745,always_xy=True).transform(a,c)
 tree=cKDTree(np.stack((U,V),axis=-1));sites=np.array(Transformer.from_crs(4326,32745,always_xy=True).transform(*ll.T)).T
 values,ids=tree.query(sites,k=64)
 gap=np.array([g.inv(np.full(64,x),np.full(64,y),a[j],c[j])[2].min()/1000 for j,(x,y)in zip(ids,ll)])
 print(k,'coarse distance km',gap.round(2))
 print('masked sample px',int(mask.sum()))
 assert gap.max()<40
 for loose in [0,1]:
  tree=cKDTree(np.argwhere(colors(k,loose))[:,::-1])
  pos=tree.query(present)[0]/av
  neg=tree.query(absent)[0]/av
  false=tree.query(present+[20,-15])[0]/av
  across=tree.query(present+[15,20])[0]/av
  new=tree.query(pred)[0]/av
  print('loose',loose,'visible quantiles',np.quantile(pos,[.5,.95,.99,1]).round(2),'12 examples',new[5:].min().round(2),new[5:].max().round(2),'positive adverse',sum(pos>=new[5:].min()),'absent adverse',sum(neg>=new[5:].min()),'shifted adverse',sum(false>=new[5:].min()),'cross shift',sum(across>=new[5:].min()))
def monthly():
 rgb=np.asarray(Image.open('p217.jpeg')).astype(float)
 r,g,b=rgb.transpose(2,0,1)
 x=np.interp(ll[:,0],np.arange(86,101,2),[11,131,250,369,489,608,728,847])
 lat=np.array([32,34,36,38])
 y=np.polyval(np.polyfit(lat,[141,283,428,578],2),-ll[:,1])
 print('monthly position range',x.min(),x.max(),y.min(),y.max())
 for name,ok in [('Oct',(r>110)&(b>130)&(g<70)),('Nov',(r<70)&(b>155)&(g>100)),('Dec',(r>180)&(g>180)&(b<80))]:
  ok[575:,650:]=False
  D=cKDTree(np.argwhere(ok)[:,::-1]).query(np.column_stack((x,y)))[0]
  print(name,'nearest pixels',np.round(D,1))
monthly()
