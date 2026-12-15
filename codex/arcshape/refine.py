"""Regression for roots on shallow final descents. Verify altitude at 501 and actual time at sea level separately."""
from multi import *
def refine(row):
    t=row['t'];x=np.array(row['x'])
    idx=next(i for i in range(len(x)-3,0,-1) if .061<x[i]<12.98)
    angle=x[idx]
    def residual(z):
        x[idx]=z
        return trial(t,x,25050)[2]
    root=brentq(residual,angle-.01,angle+.01,xtol=1e-12)
    x[idx]=root
    new=trial(t,x,25050)
    assert abs(new[2])<1e-6 and abs(root-angle)<.001
    assert min(x[:-1])>=.05 and max(x[:-1])<=13
    return dict(knot=idx,t=t,x=x.tolist(),check=new.tolist(),change_deg=root-angle)
if __name__=='__main__':
    old=json.load(open('previous.json'))
    assert sum(min(z['x'][:-1])<.05 for z in old)==2
    records=json.load(open('opt.json'))
    assert any(abs(row['check'][2]/(row['check'][-1]*m.sin(row['x'][-2]*D)))>.01 for row in records)
    Path('fine.json').write_text(json.dumps(list(map(refine,records)),indent=2)+'\n')
