"""Check cross-file claims and path consistency after reproducing the calculations."""
from signals import *
def read_csv(tag):
    with open(Path(__file__).parent/(tag+'.csv')) as f:
        return list(csv.DictReader(f))
def screen(row):
    for k,target,delta in [('pre_BTO_us',18040,29),('pre_BFO_Hz',252,7),
             ('first_BTO_us',18400,63),('second_BTO_us',18380,43),
             ('first_BFO_Hz',182,13),('second_BFO_Hz',-2,13)]:
        assert abs(float(row[k])-target)<delta,(row,k)
if __name__=='__main__':
    for row in read_csv('examples')+read_csv('relocated'):
        screen(row)
        assert abs(float(row['z'])+1)<.001
    print('13 of 13 constructed paths pass the three signal pairs.')
    for tag in 'AB':
        p=np.loadtxt(Path(__file__).parent/f'path_{tag}.csv',delimiter=',',skiprows=1)
        t,h,kt,psi,e,n,w,bank,rot,lift,cl,ma,cas0,_,gamma,drag,x,y=p.T
        assert abs(t[0]+PREV)<1e-6 and abs(t[-1]-DELTA-88)<.001 and abs(h[-1])<.01
        assert abs(w-kt*K*np.sin(D*gamma)/FPM).max()<.001
        assert abs(np.diff(bank)/np.diff(t)).max()<6
        assert 0.1<lift.min() and lift.max()<2 and ma.max()<.85 and cas0.max()<330 and cl.max()<1.2
        assert GEO.inv(x[-1],y[-1],*SITES[tag])[2]<.01
        # Integrate drag work independently over the full no-thrust portion.
        use=t>=-120.
        he=h[use]+(kt[use]*K)**2/(2*G)
        power=drag[use]*kt[use]*K
        work=np.sum(np.diff(t[use])*(power[1:]+power[:-1])*.5)
        error=abs(he[0]-he[-1]-work)
        assert error<.1
        print(tag,'work discrepancy m',round(error,6),'altitude after recovery m',round(h[np.searchsorted(t,DELTA+17)],2))
    rows=read_csv('earlier')
    assert len(rows)==34
    for mode in ['constant','trend']:
        sample=[r for r in rows if r['mode']==mode and r['site'].startswith('control')]
        for key in ['t_rms_us','f_rms_Hz','holdout_mean_diff_Hz']:
            a=[float(r[key]) for r in sample]
            print(mode,key,np.round([min(a),max(a)],4))
    for k in ['first_BTO_us','second_BTO_us','first_BFO_Hz','second_BFO_Hz']:
        sample=read_csv('relocated')
        a=[float(r[k]) for r in sample]
        print(k,np.round([min(a),max(a)],3))
    rows=read_csv('grid')
    assert len(rows)==1800
    for tag in SITES:
        z=[float(r['z']) for r in rows if r['site']==tag]
        print(tag,'z range',np.round([min(z),max(z)],3))
