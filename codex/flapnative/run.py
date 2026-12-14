from drift import *
import datetime as dt,csv,pyproj
with tempfile.TemporaryDirectory(dir='.')as temp:
 dest=Path(temp).resolve()/'high.so'
 subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC','high.c','-lm','-o',dest],check=True)
 hi=c.CDLL(str(dest));hi.high.argtypes=[GP,GP,GP,I,I,DP,F,I,F];hi.high.restype=None
def rk(grids,w,m,xy,start,days,h):
 p=np.zeros((len(xy),4));p[:,:2]=xy
 hi.high(*grids,w,m,len(p),p.ctypes.data_as(DP),start,int(days/h),h)
 return p
G=pyproj.Geod(ellps='WGS84')
def read(f):return list(csv.DictReader(open(f+'.csv')))
axes=read('axes');labels=['actual']+[x['label']+s for x in axes for s in ['m','p']]
items=[r for r in read('starts')if r['group']=='new' and r['first']=='1']
assert len(set(r['id']for r in items))==len(items)==40
obs={(x['id'],x['day'],int(x['duration'])):x for x in read('endpoints')}
schemes=[('mid',i)for i in [4,8,16,32,64]]+[('rk',i)for i in [8,16,32,64]]
def start(x):
 a,b=float(x['x']),float(x['y'])
 return [(a,b)]+[G.fwd(a,b,float(ax['az']),sign*float(ax['km'])*1000)[:2]for ax in axes for sign in [-1,1]]
if __name__=='__main__':
 grids=load('ocean.npz');w,_=stokes()
 out=np.full((40,2,3,len(schemes),11,4),np.nan)
 for date in sorted(set(x['day']for x in items)):
  idx=[i for i,x in enumerate(items)if x['day']==date]
  xy=np.array([start(items[i])for i in idx]).reshape(-1,2)
  t=(dt.date.fromisoformat(date)-dt.date(2014,3,8)).days
  for d,days in enumerate([30,90]):
   for m in range(3):
    for j,(s,k)in enumerate(schemes):
     if s=='mid':a=integrate(grids,xy,days,h=1/k,start=t,frac=.012*(m==1),wave=w,weight=float(m==2))
     else:a=rk(grids,w,m,xy,t,days,1/k)
     out[idx,d,m,j]=a.reshape(-1,11,4)
   print(date,days,len(idx),flush=True)
 assert np.isfinite(out).all()
 np.save('traj.npy',out)
