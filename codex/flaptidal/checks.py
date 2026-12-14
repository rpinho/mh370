"""Tests against independent representations. No velocity targets read."""
from tide import *
from sign import physics
from struct import unpack
from io import BytesIO

def binary(c):
    src='2n' if c=='2n2' else c
    header,body=Path('raw/'+src+'.dods').read_bytes().split(b'Data:\n')
    assert [v for v in header.decode().split() if v in ('UAMP;','UPHA;','VAMP;','VPHA;')]==['UAMP;','UPHA;','VAMP;','VPHA;']
    inp=BytesIO(body)
    def read(n,size):
        assert unpack('>II',inp.read(8))==(n,n)
        return np.frombuffer(inp.read(n*size),dtype='>f'+str(size)).astype(float)
    fields=[]
    for _ in range(4):
        a=read(52,4).reshape(4,13)
        a[a==-999]=np.nan
        assert np.array_equal(read(4,8),np.arange(546,550)/8-90)
        assert np.array_equal(read(13,8),np.arange(439,452)/8)
        fields.append(a)
    assert inp.read()==b''
    return np.stack(fields,axis=-1)

def alternate(row,buf):
    # Explicitly weighted real amplitude and lag cosine, 8-point Gauss integration.
    x,w=np.polynomial.legendre.leggauss(8)
    f=(x+1)/2
    loc=position(row,f)
    times=np.array([dt.datetime.fromisoformat(row[k]) for k in ('start','end')])
    delta=times[1]-times[0]
    days=[]
    for alpha in f:
        t=times[0]+delta*float(alpha)
        days.append(t.toordinal()+(t.hour*3600+t.minute*60+t.second+t.microsecond/1e6)/86400)
    from utide.harmonics import FUV
    F,U,V=FUV(np.array(days),np.mean(days),idx,loc[:,0].mean(),[False]*4)
    out=np.zeros(2)
    for q,(y,x) in enumerate(loc):
        j=(y+90)*8-546
        i=x*8-439
        for b in [int(j),int(j)+1]:
            for a in [int(i),int(i)+1]:
                amp=buf[b,a,:,::2]/100
                lag=buf[b,a,:,1::2]
                theta=(U[q]+V[q])[:,None]*2*np.pi-np.radians(lag)
                val=np.sum(amp*F[q,:,None]*np.cos(theta),axis=0)
                out+=val*w[q]/2*(1-abs(b-j))*(1-abs(a-i))
    return out

def controls():
    # S2 at quarter cycles against UTC clock, accounting for sine and lag signs.
    times=np.arange(0,13,3)*3600.+dt.datetime(2015,6,15,tzinfo=dt.timezone.utc).timestamp()
    s=cons.index('s2')
    A=astros(times,-21)[0][:,s]
    assert np.allclose(A,[1,1j,-1,-1j,1],atol=1e-9)
    # Independent exact mean of pure S2 over uniform synthetic intervals.
    rng=np.random.default_rng(3770)
    n=3000
    start=times[0]+rng.uniform(0,86400*75,n)
    duration=rng.uniform(500,1000,n)
    lag=rng.uniform(0,360,n)
    amp=rng.uniform(1,20,n)
    f=np.linspace(0,1,17)
    t=start[:,None]+duration[:,None]*f
    A=astros(t.ravel(),-21)[0][:,s].reshape(t.shape)
    hc=amp*.01*np.exp(-1j*np.deg2rad(lag))
    calc=np.trapezoid((hc[:,None]*A).real,x=f,axis=1)
    exact=amp/100*np.cos(2*np.pi*(start+duration/2)/43200-np.radians(lag))*np.sinc(duration/43200)
    bound=2e-6
    # Each control is a full sample of scrambled synthetic pairs.
    bad=sum(np.max(np.abs(calc[rng.permutation(n)]-exact))<=bound for _ in range(2000))
    print('S2 injections, max mean error m/s, scrambled sets passed of 2000',n,'%.10f'%max(abs(calc-exact)),bad)
    assert np.max(abs(calc-exact))<bound and bad==0
    # Test angular wrap through zero, avoiding naive mean of 359 and 1 degrees.
    h=np.exp(-1j*np.deg2rad([359.,1.]))
    assert abs(np.angle(np.mean(h)))<1e-10

if __name__=='__main__':
    controls()
    buf=np.stack([binary(c) for c in cons],axis=2)
    for c in ['m2','s2','k1','o1']:
        n,r,corr=physics(c)
        _,alt,altcorr=physics(c,1)
        print('Momentum',c,n,'lag vs lead relative residual, lag vs lead alignment',*[round(float(x),5) for x in (r,alt,corr,altcorr)])
        assert r<min(alt,physics(c,-1,1,-1)[1],physics(c,-1,-1,1)[1])
    with open('tidal.csv','w',newline='') as fp:
        w=csv.writer(fp,lineterminator='\n')
        w.writerow(['wmo','cycle','start_utc','end_utc']+[p+k+'_ms' for p in ['','utide_','nearest_','no_nodal_','midpoint_','reversed_phase_'] for k in ['east','north']])
        for row in rows:
            v=predict(row)
            ind=alternate(row,buf)
            fine=predict(row,257)[0]
            assert np.max(abs(ind-v[1]))<1e-6
            assert np.max(abs(ind-v[0]))<1e-4
            assert np.max(abs(fine-v[0]))<5e-7
            print('Cycle',row['cycle'],'max component difference m/s, alternative astronomy/binary, same astronomy/binary, finer quadrature',*['%.9f'%np.max(abs(x)) for x in [ind-v[0],ind-v[1],fine-v[0]]])
            w.writerow([row[k] for k in ['wmo','cycle','start','end']]+['%.8f'%z for z in v.ravel()])
