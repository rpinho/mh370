"""Keep the final 34 s exactly as supplied. Only adjust recovery, one angle bump and one bank bump."""
import optimize
from optimize import *
from verify import verify_one
from concurrent.futures import ProcessPoolExecutor
@lru_cache(6)
def oldshape(end,step):
    initial,t,s,a,f1,f2=prep(end,step)
    a=a.copy()
    ii=s>470.
    old=setup()[1]
    a[ii,:,0]=np.array([old(v) for v in s[ii]])
    # Start restoring original small bank from 460 s to avoid a step at 470.
    a[s>460,2,0]=[old(v)[2] for v in s[s>460]]
    return initial,t,s,a,f1,f2
def main():
    gates()
    optimize.prep=oldshape
    def f(u):
        x=np.zeros(7);x[3],x[-1]=u
        return trial(x,baseend,'R1',.15)[[0,2]]
    y=root(f,[-.24,.28],options=dict(eps=1.e-9))
    print(y,flush=True)
    x=np.zeros(7);x[3],x[-1]=y.x
    row=dict(end=baseend,x=x.tolist(),case='terminal unchanged',status=str(y.message),replace='original_late')
    Path('preserved.json').write_text(json.dumps(row,indent=2))
    with ProcessPoolExecutor(4) as pool:
        a=list(pool.map(verify_one,[(row,prod,s) for prod in ('R1','R2') for s in ('air','ground')]))
    write('preserved.csv',a)
if __name__=='__main__':main()
