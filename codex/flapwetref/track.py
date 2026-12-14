from decode import *
import gzip,csv,zipfile,collections
import shapely as sh
from pyproj import Geod,Transformer
G=Geod(ellps='WGS84')
lon,lat=55.53,-21.12
proj=Transformer.from_crs('EPSG:4326','+proj=aeqd +lat_0=-21.12 +lon_0=55.53 +datum=WGS84 +units=m',always_xy=True)
def save(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:round(float(v),7)if isinstance(v,(float,np.floating))else v for k,v in row.items()})
def read_coast():
 with zipfile.ZipFile('raw/gshhg_high.zip')as z:
  b=z.read(next(n for n in z.namelist()if n.endswith('.shp')))
 j=100
 while j<len(b):
  i,L=struct.unpack_from('>ii',b,j);start=j+8;j=start+2*L
  tp,a,c,d,e,m,n=struct.unpack_from('<i4dii',b,start)
  if a<lon<d and c<lat<e:
   xy=np.frombuffer(b,'<f8',n*2,start+44+4*m).reshape(n,2)
   if m==1 and sh.contains_xy(sh.Polygon(xy),lon,lat):
    assert 55.1<a<55.4 and d<56 and -21.5<c<-21
    return sh.Polygon(np.array(proj.transform(*xy.T)).T)
 raise ValueError('missing coast')
def grids():
 das=list(Path('raw').glob('*.das'));assert len(das)==4
 for d in das:
  t=d.read_text()
  assert all(k in t for k in ['Float32 scale_factor 3.051851E-4','Float32 add_offset 0.0','1979-01-01 00:00:00','_FillValue -32768','time: mean','m/sec'])
 M={};dates={};first=True
 for f in sorted(Path('raw').glob('u??????')):
  for c in ['u','v']:
   key=f.name[1:];date=dt.datetime.strptime(key,'%Y%m')
   z,T,H,Y,X=parse(f.with_name(c+key))
   assert (T==np.arange(len(T))+(date-dt.datetime(1979,1,1)).days+.5).all() and H[0]==2.5
   y=np.where(abs(Y+21)<2.01)[0];x=np.where(abs(X-55.5)<2.01)[0]
   assert np.allclose(X[x],np.arange(535,576)/10)and np.allclose(Y[y],np.arange(-230,-189)/10)
   grid=np.array(np.meshgrid(X[x],Y[y])).reshape(2,-1).T
   a=z[:,y[0]:y[-1]+1,x[0]:x[-1]+1].reshape(len(T),-1)
   if first:
    XY=grid;mask=a[0]!=-32768;first=False
   assert np.allclose(grid,XY,atol=1e-7,rtol=0)
   assert ((a==-32768)==(~mask)).all()
   if c=='u':uu=a.copy()
   else:
    M[key]=np.where(mask[None,:,None],np.stack([uu,a],axis=2)*.0003051851,np.nan)
    for j in range(len(T)):dates[(date+dt.timedelta(j)).date()]=M[key][j]
 print('months',len(M),len(dates),'dry',sum(~mask))
 return XY,mask,M,dates
def dgeo(x,y):
 az,_,r=G.inv(*x,*y);return np.array([np.sin(np.radians(az)),np.cos(np.radians(az))])*r/1000
def gdp():
 groups=collections.defaultdict(list)
 with gzip.open('raw/gdp.csv.gz','rt')as file:
  rows=csv.reader(file);next(rows);next(rows)
  for row in rows:
   i,t,y,x,st,end,yl,xl,lost,code,kind=row
   if not(53<float(x)<58 and -24<float(y)<-18):continue
   groups[i].append((dt.datetime.fromisoformat(t),float(x),float(y),lost,end,code))
 for i,S in groups.items():
  S.sort()
  for j,(t,x,y,lost,end,code)in enumerate(S):
   if not(54.4<x<56.6 and -22.1<y<-20.1)or np.linalg.norm(dgeo([lon,lat],[x,y]))>100:continue
   status='attached'
   if lost.startswith('1970'):status='unknown'
   elif lost and lost!=end:
    delta=(t.date()-dt.datetime.fromisoformat(lost).date()).days
    if delta>0:status='lost'
    if delta==0:status='lossday'
   after=before=None
   if j and t-S[j-1][0]==dt.timedelta(hours=6):before=S[j-1][1:3]
   if j+1<len(S)and S[j+1][0]-t==dt.timedelta(hours=6):after=S[j+1][1:3]
   yield i,t,x,y,status,before,after,code
def find(x,y,grid,mask):
 # shortlist plus exact WGS84 geodesic. In region, 0.6 deg local radius > nearest coastal candidate.
 dif=grid-[x,y];q=np.where((abs(dif)<.6).all(axis=1))[0]
 az,_,r=G.inv(np.full(len(q),x),np.full(len(q),y),*grid[q].T)
 idx=q[r.argmin()]
 dist=np.where(mask[q],r,np.inf)
 wet=q[dist.argmin()]
 assert min(dist)<35000
 degree=q[np.sum(dif[q]**2,axis=1).argmin()]
 qwet=q[mask[q]]
 nearest=qwet[np.argsort(dist[mask[q]])[:4]];w=np.sort(dist[mask[q]])[:4]
 return idx,wet,min(dist)/1000,degree,nearest,w
def run():
 coast=read_coast();grid,mask,M,dates=grids()
 rows=[];samples=[];valid=[];log=[]
 for i,t,x,y,status,p,a,code in gdp():
  point=sh.Point(*proj.transform(x,y));shore=coast.boundary.distance(point)/1000
  idx,wet,dist,deg,qs,ds=find(x,y,grid,mask)
  cls='wet' if mask[idx]else 'dry'
  key=t.strftime('%Y%m')
  v=dict(id=i,time=t.isoformat(),lon=x,lat=y,land=coast.covers(point),shore=shore,lost=status,native=cls,dry_deg=not mask[deg],dry_x=grid[idx,0],dry_y=grid[idx,1],node_x=grid[wet,0],node_y=grid[wet,1],dist=dist,available=key in M,prior=p is not None,continued=a is not None,death=code)
  log.append(v)
  if not v['available']or v['land']or a is None or(cls=='wet'and shore>25):continue
  obs=dgeo([x,y],a);prev=dgeo(p,[x,y])if p else [np.nan]*2
  over=coast.covers(sh.Point(*proj.transform(*a)))
  branch='2020'if t.year<2010 else'2023'
  row=dict(**v,era=branch,month=key,day=t.day,land_next=over,ex=obs[0],ny=obs[1],px=prev[0],py=prev[1])
  cur=M[key][:,wet]*21.6
  k=t.day-1;vec=cur[k];year=t.year
  weights=1/np.maximum(ds,1)**2
  m4=np.average(M[key][k,qs],weights=weights,axis=0)*21.6
  def timeinterp():
   # linear interpolation from adjacent noon-centered daily means at the midpoint
   dt0=t+dt.timedelta(hours=3);ds=(dt0.hour-12)/24
   neigh=dates.get(dt0.date()+dt.timedelta(days=int(np.sign(ds))))
   if neigh is None:return np.array([np.nan]*2)
   return vec*(1-abs(ds))+neigh[wet]*21.6*abs(ds)
  for name,z in [('wet',vec),('prev',prev),('zero',[0.,0.]),('four',m4),('inter',timeinterp()),('clim',cur.mean(0))]+[('shift'+str(offset),dates.get(t.date()+dt.timedelta(days=offset),np.full_like(M[key][0],np.nan))[wet]*21.6)for offset in [-14,-7,7,14]]:
   row[name+'_x'],row[name+'_y']=z
  samples.append(row);valid.append(cur)
 save('origins',log);save('cases',samples)
 for c in ['wet','dry']:
  sub=[r for r in log if r['native']==c and (c=='dry'or r['shore']<=25) ]
  print(c,len(sub),sum(v['land']for v in sub),'offshore',sum(not v['land']for v in sub))
  z=[r for r in sub if not r['land']and r['continued']]
  print('cont',len(z),'obs months',collections.Counter(r['time'][:7]for r in z if not r['available']))
  q=[r for r in samples if r['native']==c];print('data',len(q),len({r['id']for r in q}),collections.Counter(v['lost']for v in q))
 return samples,valid
if __name__=='__main__':run()
