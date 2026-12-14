import numpy as np,csv,json,shapely as s
from pyproj import Geod
from datetime import datetime,timezone
d=np.load('fixes.npz');p=d['xy'];t=d['times'];assert len(t)==373 and np.all(np.diff(t)==1800)
def stamp(hours):
 return datetime.fromtimestamp(float(t[0]+hours*3600),timezone.utc).strftime('%d %H:%M')
def write(name,rows):
 with open(name+'.csv','w',newline='')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
rows=list(csv.DictReader(open('mapped.csv')))
q=np.array([(float(r['lon']),float(r['lat']))for r in rows])
def dist(a,b):
 a,b=np.broadcast_arrays(a,b);return g.inv(*np.moveaxis(a,-1,0),*np.moveaxis(b,-1,0))[2]/1000
def lab():
 rng=np.random.default_rng(53562);n=8192
 pairs=rng.uniform([88,-39],[93,-34],(n,2));u=rng.uniform(9,50,n)
 az=rng.uniform(-180,180,n);u0=rng.uniform(0,.5,n)
 def move(pt,az,d):return np.stack(g.fwd(*pt.T,az,d*1000)[:2],axis=-1)
 ship=move(pairs,az,u*u0);end=move(ship,az+10,u*(.5-u0))
 target=move(ship,az+30,rng.uniform(100,400,n))
 floor=(dist(pairs,target)+dist(end,target)-u*.5)/2
 assert (floor<=dist(ship,target)+1e-9).all()
 assert (dist(ship,target[rng.permutation(n)])<floor).sum()>1000
 assert (dist(pairs,end)<=u*.5+1e-10).all()
 assert (dist(pairs,end[rng.permutation(n)])>u*.5).sum()>7900
 # Continuous lookup by dynamic running minimum compared against exhaustive pairs.
 a=rng.uniform(140,250,(128,65));v=3.665*1.852
 exact=np.min([a[:,i]+a[:,j]-min(30,(j-i+1)/2)*v for i in range(65) for j in range(i,min(i+61,65))],axis=0)
 assert np.max(abs(opt(a,30,True)[0]-exact))<1e-9
 print('8192 injected routes and scrambled destinations, 128 exhaustive random series passed')
def opt(d,L,outer):
 # Exact best margin over half-hour cells or fixes. Minimum over launches in a moving window.
 rate=3.665*1.852
 n=d.shape[1];h=np.arange(n)/2;src=d+h*rate
 from scipy.ndimage import minimum_filter1d
 w=2*L+(not outer)
 best=minimum_filter1d(src,size=w,axis=1,origin=(w-1)//2,mode='constant',cval=np.inf)
 val=best+d-(h+int(outer)/2)*rate
 if outer:val[:,w:]=np.minimum(val[:,w:],d[:,:-w]+d[:,w:]-L*rate)
 k=val.argmin(axis=1)
 return val.min(axis=1),k
def classify():
 tags=np.array(['visible' if r['display']=='1' else 'blank_inside' if r['atsb']=='1' else 'blank_outside' for r in rows])
 assert len(tags)==420 and np.all(np.array([r['passed'] for r in rows])=='1')
 assert len(set((r['i'],r['mode'],r['duration'])for r in rows))==420
 a=np.load('display.npz');x,y=q.T
 masks=[]
 for i,key in enumerate(('auv','dt','dhj','ph')):
  X,Y,dx,dy,W,H=a[f'ref{i}'];m=a[f'mask{i}']
  z=np.array([bool(np.unpackbits(m[int((Y-v)/dy)])[int((u-X)/dx)]) if X<=u<X+dx*W and Y-dy*H<v<=Y else False for u,v in q])
  assert np.all(z==[int(r[key])for r in rows]);masks.append(z)
 assert np.all(np.any(masks,axis=0)==(tags=='visible'))
 shapes={f['properties']['layer']:s.geometry.shape(f['geometry']) for b in ['atsb','oi']for f in json.load(open(b+'_coverage.geojson'))['features']}
 assert all(p.is_valid for p in shapes.values())
 for k,ls in [('atsb',['deeptow','auv','dhj','gophoenix']),('oi18',['oi2018']),('oi25',['oi2025p0','oi2025p1','oi2025p2'])]:
  z=np.any([[shapes[l].covers(s.Point(*u))for u in q]for l in ls],axis=0)
  assert np.all(z==[int(r[k]) for r in rows])
  outside=~z
  print(k,'intersections',z.sum(),'minimum distance to containing box lower bound km',max(0,min(shapes[l].bounds[1]for l in ls)-y.max())*110)
 print('lon lat extremes',q.min(0),q.max(0))
 for k in np.unique(tags):
  a=[r for r,b in zip(rows,tags)if b==k]
  print(k,len(a),'all display-neighbors blank',sum(int(r['display_1km'])==0 for r in a),'all ATSB neighbors out',sum(int(r['atsb_1km'])==0 for r in a))
 return tags
if __name__=='__main__':
 g=Geod(ellps='WGS84');lab();tags=classify()
 records=[];summary=[];witness=[]
 rate=3.665*1.852
 for earth,g in [('WGS84',Geod(ellps='WGS84')),('sphere',Geod(a=6371008.8,f=0))]:
  D=dist(q[:,None],p)
  ok=np.r_[False,2*dist(p[:-1],p[1:])<=3*1.852]
  for L in [60,65,76]:
   for speed in [10*1.852,12.2*1.852,17*1.852,50]:
    opti=(D[:,1:]+D[:,:-1]-speed/2)/2
    floor,k=opt(opti,L,True)
    for key in np.unique(tags):
     ix=tags==key
     summary.append(dict(earth=earth,life=L,ship_kmh=speed,group=key,n=ix.sum(),min_fix_km=round(D[ix].min(),6),min_floor_km=round(opti[ix].min(),6),
      best_spare_km=round(-floor[ix].min()-9*rate,6),possible9h=(floor[ix]<=-9*rate).sum(),best_zero_km=round(-floor[ix].min(),6),possible0h=(floor[ix]<=0).sum()))
    if earth=='WGS84':
     for i,r in enumerate(rows):
      records.append(dict(row=i,i=r['i'],turn=r['mode'],hold=r['duration'],kind=r['kind'],group=tags[i],life=L,ship_kmh=speed,
       min_fix_km=round(D[i].min(),6),min_floor_km=round(opti[i].min(),6),upper_spare_km=round(-floor[i]-9*rate,6),upper_zero_km=round(-floor[i],6)))
   for slow in [False,True]:
    test=np.where((ok|(~np.bool_(slow)))[None,:],D,np.inf)
    cost,ks=opt(test,L,False)
    for i in np.where(cost<=0)[0]:
     k=ks[i];j=np.arange(max(k-2*L,0),k)
     a=j[(test[i,j]+rate*j/2).argmin()]
     assert abs(cost[i]-(test[i,a]+test[i,k]-rate*(k-a)/2))<1e-8
     witness.append(dict(earth=earth,life=L,slow_min=30 if slow else 0,row=i,i=rows[i]['i'],turn=rows[i]['mode'],hold=rows[i]['duration'],kind=rows[i]['kind'],group=tags[i],launch=stamp(a/2),pickup=stamp(k/2),spare_zero_km=round(-cost[i],6),max_overhead_h=round(-cost[i]/rate,6)))
    print(earth,L,slow,'fixed witnesses',sum(cost<=0),'max slack km',-cost.min())
 write('constraints',records);write('summary',summary);write('fix_witness',witness)
