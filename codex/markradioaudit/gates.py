from bounds import *
from scipy.optimize import brentq

def contact(h):
    rows=np.loadtxt(src/'pullout.csv',skiprows=1,delimiter=',')
    t=rows[:,0]
    p=CubicHermiteSpline(t,rows[:,1:4],rows[:,4:7])
    assert np.max(abs(p(t,2)-rows[:,7:]))<1e-6
    assert np.all(p(np.linspace(0,t[-1],5000),1)[:,2]<0)
    assert np.max(abs(p(0)-data(4)[-1]))<1e-7
    tc=t[-1] if h==0 else brentq(lambda s:p(s)[2]-h,0,t[-1])
    assert abs(p(tc)[2]-h)<1.e-8
    return tc,p(tc)[:2]
def tests():
    orig=read('pullout_test')
    scenarios=[]
    for ep in ephem:
        for h in (0,10):
            for clock in (60,90):
                for i in pts:
                    if clock==90 and i not in [671,674,1357]:continue
                    for width in [1,2]:
                        if width==2 and i not in [671,674,1357]:continue
                        scenarios.append((ep,h,clock,i,width))
    assert len(scenarios)==len(orig)==96 and all(int(r['left'])==0 for r in orig)
    assert set(scenarios)==set((r['ep'],int(r['contact']),int(r['clock']),int(r['id']),int(r['width']))for r in orig)
    return scenarios

if __name__=='__main__':
    for h in [0,10]:
        t,pos=contact(h)
        print('contact m',h,'seconds',round(t,7),'xy m',pos.round(5),'norm m',round(size(pos),5))
    print('expected combinations',len(tests()))
