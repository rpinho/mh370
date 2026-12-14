import daily as d
from daily import *
from scipy.spatial import cKDTree
def polygonchecks(shapes):
 # Graphical boundary matching is corroboration of shape alone, never of its date.
 report=official();rows=[];rtests=[]
 rng=np.random.default_rng(7014)
 j=116
 c=(img(j).max(-1)==0);h=(img(90).max(-1)==0)
 t=np.r_[np.array([[271,203],[341,203],[341,346],[271,346],[271,203]])]
 xy=np.vstack([np.linspace(a,b,int(np.linalg.norm(a-b)),endpoint=False)for a,b in zip(t[:-1],t[1:])]).astype(int)
 # Exclude original rectangle ±5 native px from null *centers*. Other map linework retained.
 dc=rng.integers([43,44],[398,435],(6000,2))-[271,203];dc=dc[(abs(dc)>5).any(1)][:5000]
 delta=xy[None,:,:]+dc[:,None,:]
 for label,B in [('low',c),('high',h),('either',c|h)]:
  dist=nd.distance_transform_edt(~B);scores=(dist[delta[:,:,1],delta[:,:,0]]<=2).mean(1)
  actual=(dist[xy[:,1],xy[:,0]]<=2).mean()
  # Simulated random outer traces + pixel jitter + 20% missing vertices
  inj=[]
  for z in range(2500):
   points=xy[rng.random(len(xy))>.2]+rng.uniform(-1,1,2)
   inj.append(np.mean(cKDTree(points).query(xy,distance_upper_bound=2.00001)[0]<=2))
  rtests.append(dict(panel=label,visible=actual,scrambled_n=len(scores),false_positive=(scores>.7).mean(),injections=len(inj),detected=(np.array(inj)>.7).mean(),accepted=actual>.7))
  assert (scores>.7).mean()<.05 and (np.array(inj)>.7).mean()>.95
 save('line_support',rtests)
 plans={94:(442,298,522,435),98:(363,223,452,274)}
 for idx,j in [(0,94),(6,98)]:
  bounds=transform(axes[j],np.array(plans[j]).reshape(2,2))
  a=sh.box(*bounds.ravel())
  b=sh.Polygon(transform(axes[116],t))
  p=shapes[idx]
  rows.append(dict(day=report[idx]['day'],plan_km2=area(a),table_km2=report[idx]['km2'],clip_plan=area(a&box),of_plan_in_S1=area(p&a)/area(a),of_S1_in_plan=area(p&a)/area(p),CSIRO_outline_iou=iou(a,b)if idx==0 else None))
 save('plans',rows)
def masks(shapes):
 z=cumulative()
 lat=-32-(np.arange(180)+.5)/20;lon=85+(np.arange(300)+.5)/20
 xx,yy=np.meshgrid(lon,lat)
 x,y=P.transform(xx,yy)
 rows=[];allmasks=[]
 dates=np.array([r['day']for r in official()][:6])
 for i,q in enumerate(shapes[:6]):
  p=proj(q);m=[]
  for km in [-100,-35,0,35,100]:
   r=p.buffer(km*1000)
   a=sh.intersects_xy(r,x,y)
   if km==0:assert np.array_equal(a,sh.intersects_xy(q,xx,yy))
   m.append(a)
   rows.append(dict(date_label=dates[i],km=km,cells=a.sum(),cells_south34_5=a[lat<-34.5].sum(),cells_south35=a[lat<-35].sum()))
  allmasks.append(m)
 A=np.array(allmasks)
 assert np.all(A[:,:-1]<=A[:,1:])
 Z=sh.intersects_xy(z,xx,yy)
 Q=A[:,2].sum(axis=0);assert np.any(Q>1)
 assert not np.any(A[5,2])and np.flatnonzero(A[:,2,lat<-34.5].any((1,2))).tolist()==[4]
 np.savez_compressed('nominal.npz',secondary_label=dates,lat=lat,lon=lon,radius_km=np.array([-100,-35,0,35,100]),mask=A,official_interval_only=Z)
 save('sensitivity',rows)
 S=[]
 for f in [-32,-34.5,-35]:
  for i,km in enumerate([-100,-35,0,35,100]):
   B=(yy<f)&Z
   H=A[:,i].sum(0)
   S.append(dict(south_of=f,radius_km=km,n_interval=B.sum(),none=(B&(H==0)).sum(),one=(B&(H==1)).sum(),multiple=(B&(H>1)).sum(),apr1_only=(B&(H==1)&A[4,i]).sum()))
 save('ambiguity',S)
 # Compare real overlay to translated decoys, prespecified southern lobe and unshifted 6-day union.
 overlaps=[];rng=np.random.default_rng(4760)
 for label,m,c in [('six',A[:,2].any(0),Z),('april1',A[4,2]&(yy<-34.5),Z&(yy<-34.5))]:
  def jacc(a,b):return (a&b).sum()/(a|b).sum()
  shfts=rng.integers([-90,-150],[90,150],(3200,2));shfts=shfts[(abs(shfts)>20).any(1)][:2500]
  null=np.array([jacc(np.roll(m,tuple(u),(0,1)),c)for u in shfts]);assert len(null)==2500
  overlaps.append(dict(label=label,n=len(null),observed=jacc(m,c),null_max=max(null),n_ge_observed=(null>=jacc(m,c)).sum()))
 save('translation',overlaps)
def prove():
 # Area of a long line of latitude is not preserved by a single ellipsoidal geodesic chord.
 p=sh.box(92,-35,100,-32)
 assert abs(area(p)-area(p.segmentize(.01)))<1
 assert abs(area(p)-abs(G.geometry_area_perimeter(p)[0])/1e6)>1
 for j in [0,1,94,98]:
  z=geo(np.ones((36,47),bool),axes[j],500,300)
  assert z.geom_type=='Polygon' and len(z.interiors)==0
 assert not np.any(mask(np.zeros((4,20,100,3))))
 assert area(extract(64,reg=(90,-46.5,100,-41))[0])==0
 assert area(extract(72,reg=(90,-46.5,100,-41))[0])>69000
 assert abs(area(cumulative())-130782.5)<1
 for k,i in enumerate(range(76,104,4)):
  p,m=extract(i);q,_=extract(i,0);g,_=extract(i,lum=True)
  a=proj(p);b=proj(q)
  assert min((a&b.buffer(16000)).area/a.area,(b&a.buffer(16000)).area/b.area)>.70
  assert iou(p,g)>.7
if __name__=='__main__':
 decode();prove()
 shapes=evaluate();polygonchecks(shapes);masks(shapes)
