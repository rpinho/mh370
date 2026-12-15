from family import *
from scipy.optimize import minimize,root
from concurrent.futures import ProcessPoolExecutor
import os
lib=ct.CDLL(os.path.join(os.environ['POLAR_LIB_DIR'],'rapid.so'))
P=np.ctypeslib.ndpointer(dtype=np.float64,ndim=1,flags='C_CONTIGUOUS')
lib.trial.argtypes=[P,P,P,P,P,P,ct.c_int,ct.c_int,ct.c_int,ct.c_double]
lib.trial.restype=None
@lru_cache(None)
def coefficients(prod):
    grid=raw(prod)
    out=np.zeros((22,6,11,4,8))
    for i in range(22):
        for j in range(6):
            c=grid[1:,:,i:i+2,j:j+2].transpose(1,4,0,2,3).reshape(11,4,8).copy()
            for bit in (1,2,4):
                for k in range(8):
                    if bit&k:c[:,:,k]-=c[:,:,k-bit]
            out[i,j]=c
    return out.ravel()
@lru_cache(12)
def prep(end,step):
    z=setup()[0]
    initial=np.array([z[0],*loc(z),0.,-z[1]])
    t=np.unique(np.r_[np.linspace(-120.,0.,int(120/step)+1),np.linspace(0,T,25),np.linspace(T,C,7),
                     np.linspace(C,C+35,1+int(35/min(step,.1))),np.linspace(C+35,end-20,1+int((end-20-C-35)/step)),
                     np.linspace(end-20,end,1+int(20/min(step,.2)))])
    t=np.unique(np.r_[t,end-10.])
    s=np.r_[np.stack([t[:-1],(t[1:]+t[:-1])*.5],axis=1).ravel(),t[-1]]
    a=shapes(s,end)
    return initial,t,s,a,np.searchsorted(t,0),np.searchsorted(t,T)
def trial(x,end,prod='R1',step=.6,mix=0.):
    init,t,s,a,f1,f2=prep(end,step)
    angle=a@np.r_[1.,x]
    out=np.zeros(21)
    lib.trial(coefficients(prod),np.asarray(L),init,t,angle.ravel(),out,len(t),int(f1),int(f2),mix)
    h,lon,lat=out[:3]
    az,_,dist=g.inv(*goal,lon,lat)
    u=(az-g.inv(*origin,*goal)[1]-180)*d
    diag=[]
    for i,k,tm,bt,hz in [(10,f1,0,18400,182),(15,f2,T,18380,-2)]:
        alt,x0,y0,E,N=out[i:i+5]
        u1,w=met(prod)(tm,x0,y0,alt)[2:]
        down=math.hypot(E-u1,N-w)*math.tan(angle[k*2,0])
        z=np.array([alt,math.sqrt(E*E+N*N+down*down),math.atan2(E,N),x0*d,y0*d,0])
        _,bfo,freq=burst(tm,z,math.atan2(down,math.hypot(E,N)))
        diag.extend([bfo-bt,freq-hz])
    return np.array([h,math.cos(u)*dist,math.sin(u)*dist,*out[5:10],out[20],*diag,
                     min(angle[2*f2:,0])/d,max(abs(np.diff(angle[:,2])/np.diff(s)))/d,max(abs(angle[:,2]))/d])
def constraints(y):
    h,l,c,low,high,cl,cas,mach,z,a,b,m,n,s,r,w=y
    vals=np.array([low-.102,1.995-high,1.195-cl,(329.5-cas)/100,.847-mach,(z-100.)/100,
            (62-abs(a))/30,(12.8-abs(b))/12,(42-abs(m))/30,(12.8-abs(n))/12,
             s-.02,5.99-r,44.9-w])
    return vals
def solve1(request):
    end,case=request
    step=.6
    indexes={'minimal':[3,6],'post':[1,2,3,4,5,6],'prior':[0,1,2,3,4,5,6]}[case]
    @lru_cache(512)
    def fn(t):
        x=np.zeros(7);x[indexes]=t
        return trial(x,end,'R1',step)
    def equal1(t):return fn(tuple(t))[[0,2]]/100
    def gates1(t):return constraints(fn(tuple(t)))
    def score(t):return -fn(tuple(t))[1]/1000.+1e-6*(t@t)
    lim=np.array([3.,2.,2.,2.,2.,2.,3.])[indexes]
    opt=minimize(score,np.zeros(len(indexes)),constraints=[dict(type='eq',fun=equal1),dict(type='ineq',fun=gates1)],
        method='SLSQP',bounds=list(zip(-lim,lim)),options=dict(maxiter=60,eps=2e-4,ftol=1.e-6))
    x=np.zeros(7);x[indexes]=opt.x
    y=trial(x,end,'R1',.12)
    print(round(end,3),case,opt.message,'x',np.round(x,4),'y',np.round(y,4),flush=True)
    return dict(end=end,case=case,status=str(opt.message),x=x.tolist(),y=y.tolist())
if __name__=='__main__':
    gates()
    for end in [501,baseend]:
        z=trial(np.zeros(7),end)
        print('base',end,np.round(z,5),flush=True)
    with ProcessPoolExecutor(4) as pool:
        res=list(pool.map(solve1,[(end,key) for end in (501,baseend) for key in ('minimal','post','prior')]))
    Path('fit_r1.json').write_text(json.dumps(res,indent=2))
