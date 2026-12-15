from flight import *
from concurrent.futures import ProcessPoolExecutor
def test(config):
    rec,begin,end=config
    q=replace(Q,recovery=rec,begin=begin,finish=end)
    def asq(x):return replace(q,glide=x[0],shift=x[1]-x[0])
    def cost(x,step=3):
        r=simulate(asq(x),x[2],step)
        return np.r_[r.t[-1]-501,delta(END,forward(r,.4))/100]
    opt=least_squares(cost,[5.95,5.9,(1.5 if rec>20 else .55)],bounds=([1.,1.,0],[12.,12.,10]),diff_step=.0001,x_scale='jac',max_nfev=36,xtol=1e-8)
    x=opt.x
    if np.linalg.norm(cost(x))<.05:
        fine=least_squares(lambda z:cost(z,1),x,diff_step=.00005,max_nfev=10,xtol=1e-9)
        if fine.x[2]>=0:x=fine.x
    q=asq(x)
    s,r,d=summarize(q,'SE',x[2])
    miss=np.linalg.norm(delta(END,forward(r,.1)))
    passed=bool(accepted(r.t[-1]-501,miss) and s['screen'] and abs(d[:,13]).max()<1)
    row=dict(recovery=rec,begin=begin,end=end,early=x[0],late=x[1],hold=x[2],time=r.t[-1],miss=miss,screen=s['screen'],cas=s['max_KCAS'],mach=s['max_M'],load=s['max_n'],passed=passed)
    print(row,flush=True)
    return row
if __name__=='__main__':
    import gates
    gates.test()
    assert all(q['passed'] for q in json.load(open('controls.json')))
    cases=[(t,a,b) for a,b in [(70,450),(70,170),(190,310),(330,450)] for t in [25,12]]
    with ProcessPoolExecutor(3) as ex:csvout('tests.csv',list(ex.map(test,cases)))
