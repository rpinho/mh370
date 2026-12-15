import ctypes as c
from flight import *
from functools import lru_cache
from scipy.optimize import minimize
from concurrent.futures import ProcessPoolExecutor
lib=c.CDLL('../fast.so')
P=np.ctypeslib.ndpointer(dtype=np.float64,ndim=1,flags='C_CONTIGUOUS')
lib.trial.argtypes=[P,P,c.c_int,c.c_double,c.c_double,c.c_int,P]
lib.trial.restype=None
s1=m.asin(Q.sinks()[0]/185.2)
s2=calibrate(Q)
unit=delta(ORIGIN,END)
unit/=np.linalg.norm(unit)
normal=np.array([-unit[1],unit[0]])
def trial(t,x,n=1002):
    assert len(t)>=2 and len(x)==len(t)+1 and np.all(np.diff(t)>0)
    out=np.zeros(8)
    out[:2]=np.radians(ORIGIN)
    lib.trial(np.asarray(x,dtype='d'),np.asarray(t,dtype='d'),len(t),s1,s2,n,out)
    v=delta(END,out[:2])
    return np.r_[v@unit,v@normal,out[2:]]
def solve1(config):
    rec,spacing=config
    t=np.r_[rec+9.027,spacing,501.]
    @lru_cache(256)
    def raw(x):return trial(t,x)
    def obj(x):return -raw(tuple(x))[0]/1000
    def equality(x):return raw(tuple(x))[1:3]/1000
    def constraints(x):
        _,_,_,mx,mn,cl,cas,v=raw(tuple(x))
        return np.array([1.995-mx,mn-.105,1.19-cl,(329-cas)/100])
    p=minimize(obj,np.r_[np.full(len(t),6.),1.],method='SLSQP',
        bounds=[(.05,13)]*len(t)+[(0,12)],constraints=[dict(type='eq',fun=equality),dict(type='ineq',fun=constraints)],
        options=dict(eps=3e-5,ftol=1e-8,maxiter=90))
    row=dict(t=t.tolist(),x=p.x.tolist(),status=p.message,estimate=trial(t,p.x,1002).tolist(),check=trial(t,p.x,5010).tolist())
    print(rec,len(t),p.message,row['check'][:6],flush=True)
    return row
if __name__=='__main__':
    import gates
    gates.test()
    assert all(x['passed'] for x in json.load(open('controls.json')))
    plans=[[85,235,385],[55,100,190,300,410,472],[42,65,95,150,220,300,375,430,470,488]]
    with ProcessPoolExecutor(3) as ex:
        data=list(ex.map(solve1,[(r,p) for p in plans for r in [12,25,10]]))
    Path('opt.json').write_text(json.dumps(data,indent=2)+'\n')
