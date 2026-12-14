from wet import *
from acquire_local import pairs
from collections import defaultdict
H=dt.datetime(2014,3,8,tzinfo=dt.timezone.utc).timestamp()/3600
def pos(r):return np.array([float(r['lon']),float(r['lat'])])
def delta(a,b):return xy(a[None,:],b[None,:])[0]/21600
def fit(field,loc,dx,x0=30,y0=-48):
 # One or more days per spatial query
 x,y=(loc-[x0,y0])/dx;i,j=int(x),int(y);a,b=x-i,y-j
 assert 0<=i<field.shape[2]-1 and 0<=j<field.shape[1]-1
 wet=np.isfinite(field[0,:,:,0])
 dry=not wet[j+int(b>=.5),i+int(a>=.5)]
 w=np.outer([1-b,b],[1-a,a])*wet[j:j+2,i:i+2]
 corner=(np.nansum(field[:,j:j+2,i:i+2]*w[None,:,:,None],axis=(1,2))/w.sum())if w.sum()else np.zeros((len(field),2))
 if not dry:return False,corner,corner
 best=1e9
 for sy in range(max(0,j-6),min(j+8,wet.shape[0])):
  for sx in range(max(0,i-6),min(i+8,wet.shape[1])):
   if not wet[sy,sx]:continue
   d=(sy-y)**2+.87*(sx-x)**2
   if d<best:best=d;nearest=field[:,sy,sx]
 assert best<1e8
 return True,nearest,corner
def tests():
 r=np.random.default_rng(665)
 for n in range(3000):
  f=np.tile(r.normal(size=(2,1,1,2)),(1,8,8,1));x,y=r.uniform(1.55,5.45,2)
  f[:,round(y),round(x)]=np.nan
  if n%2:f[:,int(y):int(y)+2,int(x):int(x)+2]=np.nan
  status,near,corner=fit(f,np.array([x,y]),1,0,0)
  assert status and np.allclose(near,f[:,0,0])
  assert np.allclose(corner,0 if n%2 else near)
  assert not fit(f,np.array([.1,.1]),1,0,0)[0]
 print('3000 interpolation probes passed')
def getraw():
 os.chdir(P);table,samples=parse();os.chdir(here)
 good={e['id']for e in csv.DictReader(open('dry.csv'))}|{e['id']for e in csv.DictReader(open('historical.csv'))if e['dry']=='1'}
 return {(e['id'],int(t)):(np.array([x,y]),e['loss']>0 and e['loss']!=e['end']and t>=e['loss']+24)for e in table if e['id']in good for t,x,y in samples[e['begin']:e['stop']]}
def at(t,times,m):
 j=times.searchsorted(t,side='right')
 assert 0<j<len(times)
 f=(t-times[j-1])/(times[j]-times[j-1])
 return m[j-1]*(1-f)+m[j]*f
def errors(ref,observed):
 p=np.linalg.norm(ref-observed,axis=-1)*21.6
 return np.round(p,8)
def stats(which,rows):
 rng=np.random.default_rng(2718);out=[]
 for site,grid,kind in sorted(set(tuple(r[:3])for r in rows)):
  s=[r for r in rows if r[:3]==[site,grid,kind]]
  ids=sorted(set(r[3]for r in s))
  byid=[np.array([r[5:9]for r in sorted(s,key=lambda v:v[4]) if r[3]==k])for k in ids]
  for label,values in [('all',np.stack([np.mean(a,axis=0)for a in byid])),('first',np.stack([a[0]for a in byid]))]:
   advantage=values[:,0]-values[:,1]
   bounds=np.quantile(advantage[rng.integers(len(ids),size=(5000,len(ids)))].mean(1),[.025,.975])
   out.append([site,grid,kind,label,len(ids),len(s),*np.round(values.mean(0),5),*np.round(np.median(values,0),5),*np.round(bounds,5)])
 save(which,'site grid kind scope ids n zero nearest corner previous med_zero med_nearest med_corner med_previous gain_lo gain_hi',out)
def match(paths):
 w=np.load('../../flapwindqc/src/valid_508.npz');wind=RegularGridInterpolator((w['day6'],w['lat'],w['lon']),np.stack([w['u6'],w['v6']],-1))
 sets=currents()
 output=[];miss=0
 for r in csv.DictReader(open('dry.csv')):
  site=r['site'];k=r['id'];h=int(float(r['hour']));t=(h-H)/24
  loc,lost=paths[k,h];assert np.array_equal(loc,pos(r))
  if (k,h-6)not in paths:miss+=1;continue
  prev=delta(paths[k,h-6][0],loc)
  obs=delta(loc,paths[k,h+6][0])
  tag,dx,mask,times,data=sets[int(r['grid']=='coarse')]
  assert tag==r['grid']
  j=times.searchsorted(t,side='right');i=max(0,j-1)
  flag,n,c=fit(data[i:j+1],loc,dx);assert flag
  n,c=[at(t,times[i:j+1],v)for v in (n,c)]
  for lab,slip in [('bare',0),('wind1',wind([[t,*loc[::-1]]])[0]*.01*lost)]:
   output.append([site,tag,lab,k,h,*errors(np.stack([np.zeros(2)+slip,n+slip,c+slip,prev]),obs),int(lost)])
 print('missing prior motion',miss)
 save('comparison','site grid rule id hour zero nearest corner previous lost',output);stats('matched',output)
if __name__=='__main__':
 tests();match(getraw())
