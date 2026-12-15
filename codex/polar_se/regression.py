from verify import *
def powered():
    z=setup()[0]
    h=z[0];speed=z[1]
    def rhs(t,y):
        return geovel(*y,h,0.,-speed)
    from scipy.integrate import solve_ivp
    r=solve_ivp(rhs,[-120.,-509.488],loc(z),atol=1e-12,rtol=1e-11,max_step=1.)
    assert r.success
    x,y=r.y[:,-1]
    a,b,f=burst(-509.488,np.array([h,speed,np.pi,x*d,y*d,0.]),0.)
    assert abs(a-18040)<29 and abs(f-252)<7
    out=[]
    for prod in ['R1','R2']:
        p,temp,u,w=np.array([met(prod)(t,x,y,h) for t,(x,y) in zip(r.t,r.y.T)]).T
        v=np.hypot(u,speed+w)
        mach=v/np.sqrt(1.4*287.05287*temp)
        qc=p*((1+.2*mach**2)**3.5-1)
        cas=340.294*np.sqrt(5*((1+qc/101325.)**(2./7)-1))*3600/1852.
        assert max(mach)<.85 and max(cas)<330
        out.append(dict(product=prod,x=x,y=y,h=h,speed=speed,bto=a-18040,bfo=f-252,maxmach=max(mach),maxcas=max(cas),
                        ground_east=0.,ground_north=-speed,final_heading=math.atan2(-u[0],-speed-w[0])/d%360,final_tas=v[0]))
    return out
def read(path):
    with open(path) as f:return list(csv.DictReader(f))
def run_tests():
    gates()
    earlier=powered()
    write('power.csv',earlier)
    print('powered',earlier)
    rows=read('check.csv')
    assert len(rows)==32 and all(r['passes']=='True' for r in rows)
    coords=lambda r:[float(r['lon']),float(r['lat'])]
    worst=[]
    for r,s in zip(rows[::2],rows[1::2]):
        assert (r['engine'],s['engine'])==('air','ground')
        assert float(r['speedjump'])==0 and float(s['speedjump'])==0
        prior=earlier[int(r['product'][-1])-1]
        assert abs(prior['final_tas']-float(r['initial_v']))<1e-8
        worst.append([distance(coords(r),coords(s)),abs(float(r['hit'])-float(s['hit']))])
        if float(r['target'])<505:assert float(r['miss_m'])>7400
        if r['product']=='R1':
            assert abs(float(r['dt']))<.01
            if float(r['target'])>505:assert float(r['miss_m'])<2.
        else:
            assert abs(float(r['dt']))>.1
            if float(r['target'])>505:assert float(r['miss_m'])>250.
    print('maximum gaps',np.max(worst,axis=0))
    assert np.max(worst,axis=0)[0]<1 and np.max(worst,axis=0)[1]<.002
    keep=read('preserved.csv')
    assert len(keep)==4 and all(float(r['h10'])<100 and r['passes']=='True' for r in keep)
    assert abs(float(keep[0]['dt']))<.001 and 7414<float(keep[0]['miss_m'])<7416
    assert all(float(r['h10'])>=100 for r in rows)
    m=read('remove.csv')
    assert abs(float(m[0]['miss_m'])-8031.1)<1
    assert float(m[0]['maxload'])>2 and float(m[1]['maxload'])<2 and float(m[2]['maxload'])>2
    assert float(m[-1]['maxload'])<2 and abs(float(m[-1]['dt']))<.01
    # A level powered start is valid. Apply a minimum positive descent only after the second burst.
    for row in readfits():
        t=np.linspace(-120,row['end'],16001)
        a=shapes(t,row['end'])@np.r_[1.,row['x']]
        assert a[0,0]==0. and min(a[t>=T,0])>.019*d
        assert max(abs(np.diff(a[:,2])/np.diff(t)))<6*d
if __name__=='__main__':run_tests()
