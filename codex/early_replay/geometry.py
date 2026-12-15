"""Exploratory two-turn connector. Two degrees of freedom fixed by geometry alone."""
import early as e
from early import np,g,save,length,rad,proxy,clock,bfo,col,width,R
from scipy.optimize import root
def study(h):
    keep=e.knots
    def flight(series,step):
        b,t=series
        e.knots=np.array([0,t,354-t,354.])
        v=516.-18*e.knots/354
        angles=np.array([285,b,b,296])
        residual,move,p=e.Path(step)(angles,v,h,[0.,0.])
        return residual,move,p,e.basis(clock)@angles,e.basis(clock)@v
    res=root(lambda z:flight(z,.5)[1],[320,60])
    b,d=res.x
    assert res.success and 0<d<177
    u,z,p,m,s=flight(res.x,.1)
    f=bfo(p,h,m,s)-col('freq_Hz')
    e.knots=keep
    print('h=',h,'course',b,'turn s',d,'proxy miss m',length(z)*1852)
    assert length(z)<.0001
    return dict(height=h,seconds=d,middle_course=b,turn_rate=1.5*(b-285)/d,peak_accel=1.5*e.k*18/354,
                closure_m=length(z)*1852,R_max=max(abs(u[R]/width[R])),
                **{'t'+str(i):v for i,v in enumerate(u)},**{'f'+str(i):v for i,v in enumerate(f)})
if __name__=='__main__':save('geometry',[study(h) for h in e.heights])
