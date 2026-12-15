"""Post-hoc diagnostic. Enforce time and direction, report unresolved range error."""
from flight import *
from concurrent.futures import ProcessPoolExecutor


def check(row):
    q=replace(Q,**{k:float(row[k]) for k in ['recovery','roll','turn','transition']})
    vec=delta(ORIGIN,END)
    unit=vec/np.linalg.norm(vec)
    normal=np.array([-unit[1],unit[0]])
    def residuals(p):
        r=simulate(replace(q,glide=p[0]),p[1],step=2)
        target=delta(ORIGIN,forward(r))
        return [r.t[-1]-501,np.dot(normal,target)/100]
    result=least_squares(residuals,[float(row['angle']),float(row['hold'])],
                  bounds=([4.7,0],[7.,30]),diff_step=2e-5,xtol=1e-9)
    angle,hold=result.x
    q=replace(q,glide=angle)
    r=simulate(q,hold,step=1)
    xy=forward(r)
    miss=delta(END,xy)
    vec2=delta(ORIGIN,xy)
    return dict(angle=angle,hold=hold,recovery=q.recovery,turn=q.turn,roll=q.roll,
                transition=q.transition,time=r.t[-1],cross_m=np.dot(normal,vec2),
                range_short_m=np.dot(unit,vec-vec2),miss_m=np.linalg.norm(miss))


if __name__=='__main__':
    with open('fixed_attempts.csv') as f:
        rows=list(csv.DictReader(f))
    with ProcessPoolExecutor(3) as pool:
        csvout('strict.csv',list(pool.map(check,rows)))
