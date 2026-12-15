"""Find explicit connectors, no statistical inference from the optimizer."""
from early import *
from scipy.optimize import minimize
from functools import lru_cache
coarse=Path(2.)
def solve(h,cap,margin,label='peak',variant=None):
    # Parameter scales are dimensionless. Each interior knot can move, endpoints remain fixed.
    def decode(x):
        return np.r_[285.,310+20*x[:4],296.],np.r_[516.,500+20*x[4:8],498.],np.array(x[8:10])*5
    @lru_cache(None)
    def flight(*args):
        b,v,z=decode(np.array(args))
        raw,miss,_=coarse(b,v,h,z)
        if variant=='clock':raw[1]-=37.5
        if variant=='T':raw[6]+=0
        ratios=raw/np.where(R,width,29.)
        if variant!='T':ratios=ratios[R]
        return b,v,z,ratios,miss
    def obj(x):
        b,v,z,r,_=flight(*x[:10])
        group=(np.mean(r[:2]**2)+np.mean(r[2:5]**2)+np.mean(r[5:]**2))/3
        gentle=np.mean((np.diff(b)/np.diff(knots))**2)+np.mean((np.diff(v)*k/np.diff(knots))**2)
        if label=='group':return group+.0001*gentle
        if label=='gentle':return gentle+.0001*group
        return x[-1]+.0001*(gentle+group)
    def inside(x):
        b,v,z,r,miss=flight(*x[:10])
        turn=1.5*np.diff(b)/np.diff(knots)
        accel=1.5*np.diff(v)*k/np.diff(knots)
        return np.r_[cap+turn,cap-turn,.5+accel,.5-accel,x[-1]-r,x[-1]+r,
                     [(margin**2-z@z)/25] if margin else []]
    def eq(x):return flight(*x[:10])[-1]/5
    bounds=[(-2,3)]*4+[(-3,2.5)]*4+[(-margin/5,margin/5)]*2+[(0,2 if label=='gentle' else 20)]
    trials=[]
    for angles in [[310.,325.,330.,320.],[300.,305.,335.,340.]]:
        seed=np.r_[(np.array(angles)-310)/20,.65,.6,.4,.3,0.,0.,1.99]
        best=minimize(obj,seed,method='SLSQP',bounds=bounds,
            constraints=[dict(type='eq',fun=eq),dict(type='ineq',fun=inside)],
            options=dict(ftol=1e-8,eps=1e-5,maxiter=200))
        if min(inside(best.x))>=-1e-5 and max(abs(eq(best.x)))<1e-5:trials.append(best)
    if not trials:
        print('unresolved',h,cap,margin,label,variant)
        return None
    result=min(trials,key=lambda r:r.fun)
    b,v,z,r,d=flight(*result.x[:10])
    name=f'{label}_h{h:.0f}_turn{cap}_offset{margin}'+('_'+variant if variant else '')
    print(name,'score',round(max(abs(r)),3),'offset',round(length(z),2),'course',np.round(b,1),'speed',np.round(v,1),flush=True)
    return pack(b,v,h,z,name)
def run():
    params=[]
    for h in heights:
        for name,az,speed in [('radar',285.,516.),('alternate',296.,498.),('chord',314.785,500.)]:
            params.append(pack(np.repeat(az,6),np.repeat(speed,6),h,[0.,0.],name+f'_{h:.0f}'))
        for cap in [1,2]:
            for margin in [0,10]:
                params.append(solve(h,cap,margin))
        for label in ['group','gentle']:
            params.append(solve(h,1,0,label))
        for variant in ['T','clock']:
            params.append(solve(h,1,0,'peak',variant))
        params=[p for p in params if p is not None]
        save('parameters',params);summary(read("parameters"))
if __name__=='__main__':run()
