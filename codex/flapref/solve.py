from pathlib import Path
import numpy as np
import ctypes as c,struct,csv,hashlib,subprocess,tempfile
from pyproj import Geod
G=Geod(ellps='WGS84')
root=Path('../../flapnative')
origins=[(92.69278,-34.81045),(92.435,-35.87),(92.67003,-34.83235),(92.8,-35.6),(88.7091492437,-38.5781256865),(87.8673626867,-37.6483282276)]
def checked(p,h):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    return np.load(p,allow_pickle=False)
def build():
    with tempfile.TemporaryDirectory() as d:
        so=str(Path(d)/'solver.so')
        subprocess.run(['cc','-O3','-ffp-contract=off','-shared','-fPIC','integrate.c','-lm','-o',so],check=True)
        func=c.CDLL(so).advance
        func.argtypes=[c.POINTER(Grid)]*3+[c.c_int,c.c_void_p,c.c_int,c.c_double,c.c_int]
        func.restype=c.c_int
        return func
class Grid(c.Structure):
    _fields_=[('z',c.c_void_p),('dt',c.c_void_p),('nx',c.c_int),('ny',c.c_int),('nt',c.c_int),('x0',c.c_double),('y0',c.c_double),('dx',c.c_double),('dy',c.c_double)]
    def __init__(self,x,y,t,vec):
        self.field=np.ascontiguousarray(vec,dtype='f4')
        self.times=np.ascontiguousarray(t,dtype='f8')
        assert self.field.shape==(len(t),len(y),len(x),2) and np.isfinite(self.field).all()
        assert self.times[0]<=0 and self.times[-1]>30.02
        assert np.all(np.diff(t)>0)
        super().__init__(self.field.ctypes.data,self.times.ctypes.data,len(x),len(y),len(t),x[0],y[0],(x[-1]-x[0])/(len(x)-1),(y[-1]-y[0])/(len(y)-1))
def load():
    ocean={}
    for r in csv.DictReader(open('pinned.csv')):
        fn=r['file'];raw=(root/'validated'/fn).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==r['sha256']
        n=31 if fn.endswith('03') else 30
        start=raw.index(b'Data:\n')+6
        outputs=[]
        for w,length in [('>i4',n*521*921),('>f8',n),('>f8',1),('>f8',521),('>f8',921)]:
            assert struct.unpack_from('>ii',raw,start)==(length,length)
            a=np.frombuffer(raw,dtype=w,offset=start+8,count=length)
            outputs.append(a);start+=8+a.nbytes
        assert len(raw)==start
        arr,t,z,y,x=outputs
        assert z[0]==2.5 and np.array_equal(t-(np.datetime64('2014-03-08')-np.datetime64('1979-01-01')).astype(int),float(r['day0'])+np.arange(n))
        assert np.max(abs(x-30-.1*np.arange(921)))<1e-5 and np.max(abs(y+48-.1*np.arange(521)))<1e-5
        area=arr.reshape(n,521,921)[:,40:181,500:701]
        assert np.all((area>-32768)&(area<32768))
        ocean[fn]=area.astype(np.float32)*np.float32(.0003051851)
    cube=np.stack([np.concatenate([ocean[axis+'201403'],ocean[axis+'201404']]) for axis in 'uv'],-1)
    old=checked(root/'src/ocean.npz','6d7d15d3baee82d3d48d963d30f5e2e0965191739b2c4a7b740a6709e95fcd93')
    wind=Grid(old['wndx'],old['wndy'],old['wndt'][:70],np.stack([old[x+'wnd'][:70] for x in 'uv'],-1).astype(np.float32)*np.float32(.1))
    wave=checked(root/'src/wave.npz','f823570615e2e14a10bb16448bf11b5e0369b8f7bd86a036c5faca597644e677')['uv'][:32,8:37,100:141]
    return cube,Grid(np.arange(80,100.5,.5),np.arange(-44,-29.5,.5),np.arange(32),wave),wind
def current(cube,sp,dt):
    ix=np.r_[0:31:dt,31:61:dt]
    return Grid(np.arange(80,100.01,.1*sp),np.arange(-44,-29.99,.1*sp),ix-6.5,cube[ix,::sp,::sp])
def seeds(seed,n,same=False):
    rng=np.random.default_rng(seed)
    p=[]
    for k,(lon,lat) in enumerate(origins):
        if k==0 or not same:
            h=rng.uniform(-180,180,n);r=10000*np.sqrt(rng.uniform(size=n))
        p.append(np.stack(G.fwd(np.full(n,lon),np.full(n,lat),h,r)[:2],axis=-1))
    return np.array(p)
def solve():
    run=build()
    cube,wave,wind=load()
    initial=seeds(370739,1024,True)
    src=checked(root/'src/disks.npy','a7436bf9fbb48bb13c8232df5115c2d6cb8f415dcc6d44dad860b503e22f5149')
    def move(A,p,n=960,turn=20,shape=0):
        a=p.copy(order='C')
        assert a.dtype==np.float64 and a.shape[-1]==2
        assert run(A,wave,wind,a.size//2,a.ctypes.data,n,turn,shape)==0
        return a
    points=np.concatenate([seeds(713372604,4096),seeds(397791,1024)],axis=1)
    trials={'start':points}
    for k,(grid,s,t) in enumerate([('coarse',4,3),('daily',4,1),('spatial',1,3),('native',1,1)]):
        A=current(cube,s,t)
        actual=move(A,initial)
        delta=np.max(abs(actual-src[0,k,1,:,:,:2]))
        print(grid,'original midpoint max lon/lat error',f'{delta:.3e}',flush=True)
        assert delta<1e-6
        trials[grid]=move(A,points)
        if grid=='native':
            trials['extra10']=move(A,points,turn=10)
            trials['rk4']=move(A,points,shape=1)
            trials['ellipsoid']=move(A,points,shape=2)
    np.savez('../trials.npz',**trials)
if __name__=='__main__':solve()
