from transfer import *
text=Path('step.c').read_text().replace('void drift(','void track(float *pos,').replace('if(m==steps)continue;', '''pos[(m*n+i)*2]=x;pos[(m*n+i)*2+1]=y;
            if(m==steps)continue;''')
with tempfile.TemporaryDirectory(dir='.')as tmp:
 dest=Path(tmp).resolve()/'west.so';src=dest.with_suffix('.c');src.write_text(text)
 subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC',src,'-lm','-o',dest],check=True)
 native=c.CDLL(str(dest));native.track.argtypes=[FP]+lib.drift.argtypes;native.track.restype=None
locations=origins()|dict(T03=(92.2865,-35.6),Tetrick=(89.,-37.5),Q=(93.2025,-34.5613))
n=2048
settings={'wave':(1.,0.,63001),'replica':(1.,0.,63002),'wind':(0.,.012,63001),'cur':(0.,0.,63001),'both':(1.,.012,63001),'high':(0.,.03,63001)}
folder=Path('../west')
def solve(item):
 tag,field,case=item;wc,frac,seed=settings[case];rng=np.random.default_rng(seed+1)
 angle=rng.uniform(-180,180,n);radius=np.sqrt(rng.uniform(size=n))*10000
 paths=[];air=[];ends=[]
 for i,(x,y)in enumerate(locations.values()):
  src=np.stack(G.fwd(np.full(n,x),np.full(n,y),angle,radius)[:2],axis=1)
  out=np.zeros((n,4));out[:,:2]=src
  steps=1200;h=.25;t=1/72
  values=np.full((steps+1,n,2),np.nan,np.float32)
  native.track(values.ctypes.data_as(FP),field,wind,w,wc,0,n,out.ctypes.data_as(DP),seed,t,steps,h,100,frac,0,0,0,0,1,0,None)
  if i==0:
   z=integrate((field,wind),src,300,start=t,h=h,k=100,frac=frac,seed=seed,wave=w,weight=wc)
   assert np.array_equal(z,out)
  assert np.isfinite(out).all() and np.all(out[:,2]<=300)
  ok=out[:,3]==0
  assert np.array_equal(values[-1,ok],out[ok,:2].astype('f'))
  assert (np.isfinite(values[...,0])==(np.arange(steps+1)[:,None]*h<=np.where(ok,301,out[:,2]-.01))).all()
  tx,ty=values.transpose(2,0,1)
  d,j=np.where((tx>=110)&(tx<=122)&(ty>=-36)&(ty<=-18))
  paths.append(np.column_stack([d,j+i*n,tx[d,j],ty[d,j]]).astype('f'))
  air.append(values[36:53]);ends.append(out)
 x=np.concatenate(paths)
 np.savez(folder/(tag+'-'+case+'.npz'),west=x,air=np.concatenate(air,axis=1),end=np.concatenate(ends))
 print(tag,case,len(x),len(np.unique(x[:,1])),flush=True)
G=Geod(ellps='WGS84')
if __name__=='__main__':
 folder.mkdir(exist_ok=True);coarse,wind=load(Y/'ocean.npz')
 os.chdir(Y)
 try:w,_=stokes()
 finally:os.chdir(here)
 fine=ocean(11,1,1,[])
 with ThreadPoolExecutor(5)as pool:list(pool.map(solve,[(a,b,k)for a,b in [('coarse',coarse),('fine',fine)]for k in settings]))
