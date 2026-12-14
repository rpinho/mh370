from pathlib import Path
import subprocess,tempfile,ctypes as c,numpy as np
F=c.c_double;I=c.c_int;DP=c.POINTER(F);FP=c.POINTER(c.c_float)
class Grid(c.Structure):
    _fields_=[(name,I) for name in ('nx','ny','nt')]+[(name,F)for name in ('x0','y0','dx','dy')]+[('t',DP),('uv',FP)]
    def __init__(self,x,y,t,uv):
        tx=np.ascontiguousarray(t,dtype=float);field=np.ascontiguousarray(uv,dtype=np.float32)
        dx=(x[-1]-x[0])/(len(x)-1);dy=(y[-1]-y[0])/(len(y)-1)
        assert field.shape==(len(t),len(y),len(x),2) and min(field.shape)>=2 and dx>0 and dy>0 and min(np.diff(t))>0
        assert max(abs(x-(x[0]+dx*np.arange(len(x)))))<.001
        assert max(abs(y-(y[0]+dy*np.arange(len(y)))))<.001
        super().__init__(len(x),len(y),len(t),x[0],y[0],dx,dy,tx.ctypes.data_as(DP),field.ctypes.data_as(FP))
        self.tx,self.values=tx,field
GP=c.POINTER(Grid)
def compile_step():
    with tempfile.TemporaryDirectory(dir='.') as temp:
        dest=Path(temp).resolve()/'step.so'
        subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC','step.c','-lm','-o',dest],check=True)
        lib=c.CDLL(str(dest))
        lib.query.argtypes=[GP,F,F,F,DP];lib.query.restype=I
        lib.drift.argtypes=[GP,GP,GP,F,F,I,DP,c.c_uint64,F,I,F,F,F,F,F,F,F,I,I,DP];lib.drift.restype=None
    return lib
lib=compile_step()
def load(path):
    with np.load(path)as f:
        a=np.stack([f['u'],f['v']],-1).astype('f')
        a[a==-32768]=np.nan
        a*=.0003051851
        w=np.stack([f['uwnd'],f['vwnd']],-1).astype('f')*.1
        assert np.isfinite(w).all()
        return Grid(f['x'],f['y'],f['t'],a),Grid(f['wndx'],f['wndy'],f['wndt'],w)
def sample(g,day,x,y):
    arr=np.zeros(2)
    return lib.query(g,day,x,y,arr.ctypes.data_as(DP)),arr
def integrate(grids,xy,duration,regions=(),start=0,h=.25,k=0,frac=0,theta=0,mid=True,seed=101,extra=0,turn=None,low=0,wave=None,weight=0,rot=0):
    xy=np.asarray(xy,float)
    reg=np.ascontiguousarray(regions,dtype=float).reshape(-1,3)
    assert xy.ndim==2 and xy.shape[1]==2 and np.isfinite(xy).all()
    assert h>0 and k>=0 and duration>0 and int(duration/h)*h==duration and len(xy)<1000000
    a,w=grids
    assert max(a.tx[0],w.tx[0])<=start and min(a.tx[-1],w.tx[-1])>=start+duration
    out=np.full((len(xy),7+3*len(reg)),np.inf)
    out[:,:2]=xy;out[:,2:4]=0
    if wave is None:assert not weight;wave=w
    assert wave.tx[0]<=start and wave.tx[-1]>=start+duration
    lib.drift(a,w,wave,weight,rot,len(xy),out.ctypes.data_as(DP),seed,start,int(duration/h),h,k,frac,theta,extra,theta if turn is None else turn,low,mid,len(reg),reg.ctypes.data_as(DP))
    return out

def stokes():
    from scipy.ndimage import distance_transform_edt
    a=np.load('wave.npz')['uv']
    assert a.shape==(510,105,185,2)
    wet=np.isfinite(a[...,0])
    assert np.array_equal(wet,np.isfinite(a[...,1]))
    print('wet min/max fraction, mask flips',wet.mean((1,2)).min(),wet.mean((1,2)).max(),int((wet!=wet[0]).sum()))
    b=np.nan_to_num(a)
    for i in range(len(a)):
        ii=distance_transform_edt(~wet[i],return_distances=False,return_indices=True)
        a[i]=a[i][tuple(ii)]
    assert np.all(a[wet]==b[wet]) and np.isfinite(a).all()
    return [Grid(np.arange(30,122.1,.5),np.arange(-48,4.1,.5),np.arange(510),uv)for uv in [a,b]]
