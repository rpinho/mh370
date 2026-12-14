from pathlib import Path
import numpy as np, hashlib,csv,os,sys,datetime as dt
here=Path.cwd()
A=Path('../../flaparrival/src').resolve()
P=Path('../../flappassage/src').resolve()
sys.path[:0]=[str(A),str(P)]
# Load only source-file parsers. No computed contact records.
from pack import parse as unpack
import importlib.util
spec=importlib.util.spec_from_file_location('coast',P/'coast.py')
cc=importlib.util.module_from_spec(spec);sys.modules['coast']=cc;spec.loader.exec_module(cc)
from rawmeta import parse
import shapely as sh
from scipy.interpolate import RegularGridInterpolator
from scipy.spatial import cKDTree
def save(name,head,rows):
 with open(name+'.csv','w')as h:
  out=csv.writer(h,lineterminator='\n');out.writerow(head.split());out.writerows(rows)
def dry(mask,x,dx):
 a=(x-[30,-48])/dx
 ix,iy=np.floor(a+.5).astype(int).T
 assert (ix>=0).all()and(iy>=0).all()
 return mask[iy,ix]
def xy(a,b):
 return (b-a)*[111195.08023,111195.08023]*np.column_stack((np.cos(np.radians(a[:,1])),np.ones(len(a))))
def probe():
 r=np.random.default_rng(33432)
 m=r.random((131,231))<.14
 x=r.uniform([30.1,-47],[70,-10],(6000,2))
 expected=[m[np.argmin(abs(np.arange(131)*.4-48-y)),np.argmin(abs(np.arange(231)*.4+30-x))]for x,y in x]
 assert np.array_equal(expected,dry(m,x,.4))
 xx=x+r.uniform(-.17,.17,x.shape)
 sign=xy(x,xx)
 assert (np.sign(sign)==np.sign(xx-x)).all()
 assert np.max(abs(sign[:,0]+xy(xx,x)[:,0]))<50
 a=np.full((len(x),2),[1.,-.5])
 direction=np.column_stack([np.cos(np.radians(x[:,1])),np.ones(len(x))])
 y=x+a*21600/111195.08023/direction
 assert np.max(abs(xy(x,y)/21600-a))<1e-10
 assert (np.linalg.norm(xy(x,y)/21600+a,axis=1)>2).all()
 print('6000 mask controls and 6000 drift controls pass',flush=True)
def currents():
 co=np.load('../../flapnative/src/ocean.npz')
 fields=[];times=[]
 for r in csv.DictReader(open(A/'manifest17-1-1.csv')):
  path=(A/r['file']).resolve()
  data=path.read_bytes()
  assert hashlib.sha256(data).hexdigest()==r['sha256']
  t,x,lat,lon=unpack(path.name,data)
  if not times and path.name.startswith('u'):mask=x[0]==-32768
  assert ((x==-32768)==mask).all()
  i=np.searchsorted(co['t'],t[::3])
  assert np.array_equal(t[::3],co['t'][i]) and np.array_equal(x[::3,::4,::4],co[path.name[0]][i])
  if path.name.startswith('u'):u=x;times.extend(t)
  else:
   assert np.array_equal(t,times[-len(t):])
   fields.append(np.stack([u[:,:410,:330],x[:,:410,:330]],-1))
 dd=np.concatenate(fields).astype('f');dd[dd==-32768]=np.nan;dd*=.0003051851
 small=np.stack((co['u'],co['v']),-1).astype('f');small[small==-32768]=np.nan;small*=.0003051851
 assert np.array_equal(np.isnan(small[0,:,:,0]),mask[::4,::4])
 return [('native',.1,mask,np.array(times),dd),('coarse',.4,mask[::4,::4],co['t'],small)]
def run():
 probe()
 sets=currents()
 os.chdir(P)
 table,samples=parse();sites=cc.resolve()
 polys=[sh.Polygon(l)for l in cc.parts('gshhg_high.zip')if l.is_closed and l.length>.002]
 land=sh.STRtree(polys)
 for polygon in polys: sh.prepare(polygon)
 os.chdir(here)
 h=samples[:,0];x=samples[:,1:]
 basetime=dt.datetime(2014,3,8,tzinfo=dt.timezone.utc).timestamp()/3600
 t=(h-basetime)/24
 ids=np.repeat([k['id'] for k in table],[k['stop']-k['begin'] for k in table])
 def step(n):
  return (np.roll(ids,-n)==ids)&(np.roll(h,-n)-h==6*n)
 onland=np.zeros(len(x),bool)
 for polygon in polys:
  x0,y0,x1,y1=polygon.bounds
  pick=(x[:,0]>=x0)&(x[:,0]<=x1)&(x[:,1]>=y0)&(x[:,1]<=y1)
  if pick.any():onland[pick]|=sh.intersects_xy(polygon,x[pick,0],x[pick,1])
 results=[];events=[];step1=step(1)
 for site,geom in sites.items():
  shore=cc.distance(x,geom)
  near=cc.d_geo(x,np.tile((55.53,-21.12)if site=='Reunion'else(57.55,-20.28),(len(x),1)))<=100 if site in ('Reunion','Mauritius')else shore<=50
  i=np.where(near&~onland&(x[:,0]>30.2)&(np.arange(len(x))<len(x)-1))[0]
  seg=step(1)[i]&~onland[i+1]
  cross=np.zeros(len(i),bool)
  cross[land.query(sh.linestrings(np.stack([x[i],x[i+1]],1)),predicate='intersects')[0]]=True
  seg&=~cross
  for tag,dx,mask,times,field in sets:
   stop=dry(mask,x[i],dx);mid=dry(mask,.5*(x[i]+x[i+1]),dx)
   if site=='Reunion' and tag=='native':
    ok=seg&(shore[i]>1)&(shore[i+1]>1)
    save('historical','id hour lon lat next_lon next_lat shore dry previous',[[ids[a],int(h[a]),*x[a],*x[a+1],shore[a],int(m),int(a>0 and step1[a-1])]for a,m in zip(i[ok],stop[ok])])
   for gate in [1,0,3]:
    for window in ['match','all']:
     sel=(shore[i]>gate)&((window=='all')|((t[i]>=0)&(t[i]<=508)))
     valid=sel&seg&(shore[i+1]>gate)&((window=='all')|(t[i+1]<=508))
     follow=valid&step(4)[i]&((window=='all')|(t[i]+1<=508))
     for k in range(1,5):
      follow&=~onland[(i+k)%len(x)]&(shore[(i+k)%len(x)]>gate)
     def count(q):return [q.sum(),len(np.unique(ids[i[q]]))]
     row=[site,tag,gate,window]
     for subset in [sel,sel&stop,valid,valid&stop,valid&mid&~stop,follow&stop,follow&(stop|mid)]:row.extend(count(subset))
     results.append(row)
     if gate==1 and window=='match':
      print(row,flush=True)
      for a in i[valid&stop]:
       events.append([site,tag,ids[a],h[a],*x[a],*x[a+1],shore[a]])
 save('records','site grid shore window '+' '.join(f'{k} {k}_ids'for k in 'water dry clean start midpoint day_start day_any'.split()),results)
 save('dry','site grid id hour lon lat next_lon next_lat shore',events)
if __name__=='__main__':run()
