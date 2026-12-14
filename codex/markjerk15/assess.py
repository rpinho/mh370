from fit import *
from itertools import product
from multiprocessing import Pool
from math import comb
def independently(grid,x,t):
    # Truncated-power representation with jumps of highest derivative.
    order=x.shape[1]-1
    p=np.array(x[0,:order],dtype=np.longdouble)
    jumps=np.diff(np.r_[0.,x[:-1,-1]]).astype(np.longdouble)
    knots=(grid[:-1]-grid[0]).astype(np.longdouble)
    points=(t-grid[0]).astype(np.longdouble)
    idx=np.searchsorted(knots,points,side='right')
    pref=[np.r_[0,np.cumsum(jumps*(-knots)**k)][idx] for k in range(order+1)]
    y=[]
    for d in range(order):
        m=order-d
        initial=sum(p[k]*points**(k-d)/factorial(k-d) for k in range(d,order))
        control=sum(comb(m,k)*pref[k]*points**(m-k) for k in range(m+1))/factorial(m)
        y.append(initial+control)
    return np.stack(y,axis=-1).astype(float)
def evaluate(setting):
    order,n,wide,width,site,cap,required,savecurve=setting
    result=challenge(order,n,wide,width,site,cap,required)
    info=dict(site=site or 'baseline',order=order,cap=cap,width_ft=width,required=required if site else 0,
              extended=int(wide),grid_hz=n)
    curve=[]
    if result is None:
        return dict(**info,status='infeasible_grid',lower=np.nan,upper=np.nan,acc=np.nan,drift=np.nan,
                    integration=np.nan,feet=np.nan,h0=np.nan,h1=np.nan,v0=np.nan,v1=np.nan,linear=np.nan,full=np.nan),curve
    grid,ints,x,upper,lower,drift=result
    independent=independently(grid,x,grid)
    err=np.max(abs(independent-x[:,:order]))
    assert err<1e-7,(info,err)
    values=independent[np.searchsorted(grid,ints),0]+ref(ints)
    feet=np.max(abs(values-base[ints,2]))/.3048
    assert feet<width+1e-5,(info,feet,err)
    acc=max(abs(independent[:,2])) if order==3 else max(abs(x[:-1,2]))
    if cap:assert acc<=cap+1.e-6
    assert max(abs(x[:-1,-1]))<=upper+1.e-6
    pos=independent[np.searchsorted(grid,times)]
    h=pos[:,0]+ref(times)
    v=pos[:,1]-70
    if site:
        c,u,w=coefficients(site)
        linear=c+u*v[0]+w*v[1]
        full=check_drop(site,h,v)
        assert linear>=required-1.e-5
        if savecurve:
            assert full>132.
            assert width==0 or feet<.5
    else:linear=full=np.nan
    if savecurve:
        for tt,point,u in zip(grid,independent,x[:,-1]):
            curve.append(dict(**info,time=tt,h=point[0]+ref(tt),vz=point[1]-70,a=point[2],jerk=u if tt!=grid[-1] else np.nan))
    return dict(**info,status='fit',lower=lower,upper=upper,acc=acc,drift=drift,integration=err,feet=feet,
                h0=h[0],h1=h[1],v0=v[0],v1=v[1],linear=linear,full=full),curve

def cases():
    for (order,cap),width,site in product([(2,0),(3,0),(3,5),(3,6),(3,8)],[0.,.5],[None,*sites]):
        for n in [16,32,64]:
            yield (order,n,False,width,site,cap,132.,False)
        yield (order,32,True,width,site,cap,132.,False)
    for width,site,cap in product([0.,.49],sites,[0,6]):
        yield (3,32,False,width,site,cap,132.002,True)
if __name__=='__main__':
    with Pool(3) as pool:
        results=pool.map(evaluate,cases(),chunksize=2)
    rows=[r[0] for r in results]
    save('bounds.csv',rows)
    save('curves.csv',sum([r[1] for r in results],[]))
    print('Total fits including infeasible',len(rows))
    fits=[r for r in rows if r['status']=='fit']
    print('Highest integration error',round(max(r['integration'] for r in fits),10))
    print('Maximum nonlinear shift Hz',round(max(abs(r['linear']-r['full']) for r in fits if r['site']!='baseline'),8))
    for r in rows:
        if r['status']!='fit':
            assert r['cap']==5
            assert any(s['site']==r['site'] and s['width_ft']==r['width_ft'] and s['extended']==r['extended'] and s['order']==2 and s['lower']>5 for s in rows)
        elif r['grid_hz']==64:
            matches=[s for s in rows if s['grid_hz'] in [16,32] and all(s[key]==r[key] for key in ['site','order','cap','width_ft','required','extended'])]
            assert len(matches)==2
            assert r['upper']<=min(s['upper'] for s in matches)+1e-5
            assert r['upper']>=max(s['lower'] for s in matches)-1e-5
