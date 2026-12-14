"""Intersect wet support. Single thread while setting guard. Keep both grids alive."""
import november as no, transfer as tr,westtracks as wt
from transfer import *
from score import measurements
def build(txt,old,fn):
 src=txt.replace('static int flow(','''static const Grid *mask;
void guard(const Grid *g){mask=g;}
static int flow(''').replace('if(sample(w,q,x,y,&f,&g))', '''if(mask){
        double ax=(x-mask->x0)/mask->dx, ay=(y-mask->y0)/mask->dy;
        if(ax<0||ay<0||ax>=mask->nx-1||ay>=mask->ny-1)return 1;
        if(isnan(mask->uv[2*((int)floor(ax+.5)+mask->nx*(int)floor(ay+.5))]))return 2;
    }
    if(sample(w,q,x,y,&f,&g))''')
 assert src.count('if(mask)')==1
 with tempfile.TemporaryDirectory(dir='.')as tmp:
  dest=Path(tmp).resolve()/'both.so';p=dest.with_suffix('.c');p.write_text(src)
  subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC',p,'-lm','-o',dest],check=True)
  obj=c.CDLL(str(dest));obj.guard.argtypes=[GP];obj.guard.restype=None
  method=getattr(obj,fn);method.argtypes=getattr(old,fn).argtypes;method.restype=None
  return obj
tr.solver=build(Path('switch.c').read_text(),tr.solver,'switchflow')
no.native=build(wt.text,no.native,'track')
test()
coarse,no.wind=load(Y/'ocean.npz');no.w=no.wind
fine=ocean(17,1,1,[])
os.chdir(Y)
try:w,_=stokes()
finally:os.chdir(here)
paths=[];late=[]
for label,g,guard in [('coarse',coarse,fine),('native',fine,coarse)]:
 assert (np.isnan(guard.values[:,...,0])==np.isnan(guard.values[0,...,0])).all()
 tr.solver.guard(guard);no.native.guard(guard)
 rng=np.random.default_rng(9834)
 pos=rng.uniform([30,-48],[122,4],(8192,2))
 ix,iy=[np.floor((p-z)/h+.5).astype(int) for p,z,h in [(pos[:,0],guard.x0,guard.dx),(pos[:,1],guard.y0,guard.dy)]]
 dry=np.isnan(guard.values[0,iy,ix,0])
 injected=sim(g,g,no.wind,w,1,pos,days=0)
 expected=dry|np.isnan(g.values[0,np.floor((pos[:,1]-g.y0)/g.dy+.5).astype(int),np.floor((pos[:,0]-g.x0)/g.dx+.5).astype(int),0])
 assert np.array_equal(expected,injected[:,3]==2)
 print(label,'guard checks',len(pos),sum(expected))
 base=np.load('../raw/'+('13-1-1-coarse' if label=='coarse' else '17-1-1-base')+'.npy')
 n=4096;rng=np.random.default_rng(370732+7)
 angle=rng.uniform(-np.pi,np.pi,n);rad=np.sqrt(rng.random(n))*1e4/111195.0802335329
 out=[]
 for i,(x,y)in enumerate(origins().values()):
  xy=np.column_stack([x+rad*np.cos(angle)/np.cos(np.radians(y)),y+rad*np.sin(angle)])
  z=sim(g,g,no.wind,w,509,xy)
  assert (z[:,2]<=base[i,:,2]).all() and (z[:,4]>=base[i,:,4]).all()
  kept=z[:,3]==0
  assert np.array_equal(z[kept],base[i,kept])
  out.append(z)
 p=Path('../raw/common-'+label+'.npy');np.save(p,np.array(out));paths.append(p)
 with ThreadPoolExecutor(4) as pool:
  late.extend(r for pair in pool.map(no.calc,[(label,g,i,.012,0) for i in range(71311,71323)])for r in pair)
measurements(paths,'common')
save('sharedlate','grid seed site windage turn water retained ever center upper maxever exit dry',late)
for tag in ['coarse','native']:
 for site in ['A','SE']:
  a=[r[5:10]for r in late if r[0]==tag and r[2]==site]
  print(tag,site,np.mean(a,axis=0))
