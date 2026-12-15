from optimize import *
def reach(case):
    # Diagnostic with variable arrival time, preserving the initial conditions.
    idx={'post':[1,2,3,4,5,6],'prior':[0,1,2,3,4,5,6]}[case]
    @lru_cache(500)
    def raw(z):
        x=np.zeros(7);x[idx]=z[:-1]
        return trial(x,baseend+z[-1]*100,'R1',.7)
    def equal(z):
        y=raw(tuple(z))
        return y[:3]/1000
    def ieq(z):return constraints(raw(tuple(z)))
    ini=np.array([0.,-.7,-.9,-1.,-1.1,-1.2,.4,.8])
    lims=np.array([3.,2.,2.,2.,2.,2.,3.])[idx]
    s=minimize(lambda z:z[-1]+1.e-6*np.sum(z[:-1]**2),ini[idx+[7]],method='SLSQP',
        constraints=[dict(type='eq',fun=equal),dict(type='ineq',fun=ieq)],
        bounds=list(zip(-lims,lims))+[(.01,1.45)],options=dict(eps=5e-5,ftol=1e-7,maxiter=70))
    end=baseend+s.x[-1]*100
    x=np.zeros(7);x[idx]=s.x[:-1]
    y=trial(x,end,'R1',.1)
    print(case,'time',end,s.message,x,'check',y,'min',min(constraints(y)),flush=True)
    return dict(end=end,case=case,status=s.message,x=x.tolist(),y=y.tolist())
if __name__=='__main__':
    gates()
    with ProcessPoolExecutor(2) as pool:
        result=list(pool.map(reach,['post','prior']))
    Path('extension.json').write_text(json.dumps(result,indent=2))
