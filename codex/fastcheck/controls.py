"""Geographic controls for the two candidate paths. Fit no altitude in these tests."""
from examples import *
def best():
    with open(Path(__file__).parent/'examples.csv') as handle:row=next(csv.DictReader(handle))
    return Model(tas=233,h=1900,heading=float(row['heading_deg']),glide=float(row['glide_deg']),
        turn=26,roll=10,recovery=16),float(row['pre_turn_hold_s'])
def grid(q):
    # Vary only the initial heading. Keep all roll and lift parameters of A fixed.
    headings=list(range(0,360))
    rows=[]
    for heading in headings:
        v=replace(q,heading=heading)
        r=simulate(v,5.,2)
        for name,site in SITES.items():
            a,b,obs,z=residual(v,site,r,.25)
            rows.append(dict(site=name,heading=heading,t1_us=obs[0],t2_us=obs[1],z=z))
    save('grid',rows)
    for name in SITES:
        zz=[r['z'] for r in rows if r['site']==name]
        print(name,'z range',np.round([min(zz),max(zz)],4),'at 225',round(zz[225],4))
def relocate(q,sec):
    rows=[]
    r=simulate(q,5.,.7)
    t=np.unique(np.r_[np.arange(0,r.t[-1],.1),DELTA,r.t[-1]])
    h,v,chi,e,n,_=r.sol(t)
    i=np.searchsorted(t,DELTA)
    for y in np.linspace(-33.,-36,11):
        dx,yy=walk(0,y,e,n,h,True)
        w=1/np.square([63.,43.])
        def loss(x):
            pair=np.array([bto(x,y,h[0],0),bto(x+dx[i],yy[i],h[i],DELTA)])
            return w@(pair-[18400,18380])/m.sqrt(w.sum())+1
        x=brentq(loss,85,100)
        end=x+dx[-1],yy[-1]
        a,b,obs,z=residual(q,end,r,.1)
        assert abs(z+1)<.0001
        f=frequency(q,r,a,b)
        p,*_=preturn(q,x,y,deg=3.2,beta=30.,seconds=sec,end=-5.,off=120.,roll=10.,step=.7)
        rows.append(dict(site=f'control_{-y:.1f}',first_lon=x,first_lat=y,end_lon=end[0],end_lat=end[1],
             pre_lon=p[0],pre_lat=p[1],pre_h_m=p[2],pre_tas_kt=p[3],pre_heading_deg=p[4],
             pre_BTO_us=p[5],pre_BFO_Hz=p[6],first_BTO_us=obs[0],second_BTO_us=obs[1],
             first_BFO_Hz=f[0][2],second_BFO_Hz=f[1][2],z=z))
    save('relocated',rows)
    print('controls 00:11',np.round([[r['pre_BTO_us'],r['pre_BFO_Hz']] for r in rows],2))
if __name__=='__main__':
    q,sec=best()
    relocate(q,sec)
    grid(q)
