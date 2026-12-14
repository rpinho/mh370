from pathlib import Path
exec(Path('dense.py').read_text().split('expected=')[0])
expected={(r['grid'],int(r['seed']),r['site'],r['wind']):r['sha256']for r in rows('dense.csv')}
base=Path('../../flapsegment/src').resolve()
source=Path('switch.c').read_text()
snippet="""
static inline int at_reunion(double x,double y){
 return x>55.15 && x<55.9 && y> -21.45 && y< -20.75;
}
static inline int record(double *p,double x0,double y0,double x1,double y1,double begin,double step,int provisional){
 double hit=coast_hit(x0,y0,x1,y1);
 if(isnan(hit))return 1;
 if(!isfinite(hit))return 0;
 double lon=x0+hit*(x1-x0),lat=y0+hit*(y1-y0);
 int here=at_reunion(lon,lat);
 if(provisional){p[5]=here?2.:1.;return 0;}
 if(p[0]<0){p[0]=begin+hit*step;p[1]=(double)here;p[2]=lon;p[3]=lat;}
 if(here&&p[4]<0)p[4]=begin+hit*step;
 return 0;
}
"""
source='#include "coast_hit.h"\n'+snippet+source.replace('const double *regions){','const double *regions,double *events){').replace('if(err){r[2]+=h*.5;', '''if(err){
                 if(record(events+6*i,x,y,x+dx*dt*.5,y+dy*dt*.5,m*h,h*.5,1))r[0]=NAN;
                 r[2]+=h*.5;''').replace('if(r[1]<-25', '''if(record(events+6*i,r[0],r[1],x,y,m*h,h,0))x=NAN;
            if(r[1]<-25''')
with tempfile.TemporaryDirectory(dir='.')as tmp:
 file=Path(tmp).resolve()/'track.c';file.write_text(source);dest=file.with_suffix('.so')
 subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC','-I',base,file,base/'coast.c','-lm','-o',dest],check=True)
 seg=c.CDLL(str(dest));seg.coast_init.argtypes=[c.c_char_p]
 assert seg.coast_init(b'../../flapcoastgeo/src/shore.bin')==0
 seg.switchflow.argtypes=solver.switchflow.argtypes+[DP];seg.switchflow.restype=None
def run(field,wind,seed,x,days=508,diff=100):
 n=len(x);r=np.full((n,11),np.inf);r[:,:2]=x;r[:,2:4]=0;r[:,10]=-1
 reg=np.array([[55.5,-21.1,508.],[60,-21.1,508.]])
 v=np.full((n,6),-1.)
 seg.switchflow(field,coarse,509,wind,w,1 if diff else 0,0,n,r.ctypes.data_as(DP),seed,1/72,days*4,.25,diff,0,20,.1 if diff else 0,20,0,1,2,reg.ctypes.data_as(DP),v.ctypes.data_as(DP))
 assert np.isfinite(r[:,:4]).all()
 return r,v
def controls():
 n=4096
 vals=np.zeros((2,2,2,2));vals[...,0]=2.5
 field=Grid(np.array([30.,100.]),np.array([-45.,-10.]),np.array([-1.,10.]),vals)
 x=np.column_stack([np.full(n,54.75),np.random.default_rng(3799).uniform(-21.18,-21.08,n)])
 for shift in [0,-1]:
  r,v=run(field,winds['v6'],161,x+[0,shift],1,0)
  assert np.all((v[:,0]>=0)==(shift==0))
  assert np.all((v[:,1]==1)==(shift==0))
  assert (v[:,4]==v[:,0]).all()
 print('4096 positive and displaced tests each')
controls()
def one(job):
 label,seed=job;field=sets[label];n=2048
 rng=np.random.default_rng(seed+7)
 angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
 result=[]
 for site,(x,y)in list(origins().items())[:2]:
  xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
  for tag,wind in winds.items():
   r,v=run(field,wind,seed,xy)
   assert hashlib.sha256(r.tobytes()).hexdigest()==expected[label,seed,site,tag]
   near=r[:,4]<=100;first=v[:,1]==1;other=v[:,1]==0;anytouch=v[:,4]>=0;dry=r[:,3]==2
   end=111.195*np.hypot((r[:,0]-55.5)*np.cos(np.radians((r[:,1]-21.1)/2)),r[:,1]+21.1)
   result.append([label,seed,site,tag,n,near.sum(),first.sum(),(first&(v[:,0]>418)).sum(),anytouch.sum(),other.sum(),(near&other).sum(),dry.sum(),(dry&(end<=100)&(v[:,0]<0)).sum(),((v[:,5]==2)&(v[:,0]<0)).sum(),(first&~near).sum(),hashlib.sha256(v.tobytes()).hexdigest()])
 print(label,seed,flush=True)
 return result
with ThreadPoolExecutor(6)as ex:table=[r for block in ex.map(one,[(name,seed)for seed in range(115001,115017)for name in sets])for r in block]
head='n near first late anytouch other anyOtherAndNear dry dryNearNoTouch provisionalNearNoTouch firstNoNear'
save('touch','grid seed site wind '+head+' sha256',table)
out=[];effects=[];draw=np.random.default_rng(139).integers(16,size=(65536,16))
for name in sets:
 for tag in winds:
  raw=[]
  for site in ['A','SE']:
   m=np.array([r[4:-1] for r in table if r[0]==name and r[2:4]==[site,tag]])
   assert m.shape==(16,11)
   out.append([name,tag,site,*m.sum(0)])
   raw.append(m[:,2]/2048)
  d=raw[1]-raw[0]
  effects.append([name,tag,d.mean(),*np.quantile(d[draw].mean(1),[.025,.975]),(d>0).sum()])
save('touchsummary','grid wind site '+head,out)
save('toucheffects','grid wind SEminusA lo hi npos',effects)
