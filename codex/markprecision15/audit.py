import numpy as np
import csv,zipfile,json
from numpy.linalg import norm

Y=60*1852/2**18
X=60*1852/2**17
Q=0.3048
DEG=np.pi/180
def coords(j,i,L=37.):
    return X*j*np.cos(DEG*(L-i/2**18)),Y*i
def cell_error(j,i,w):
    x,_=coords(j,i)
    return np.maximum.reduce([abs(coords(j+u,i+v)[0]-x) for u in (-w,w) for v in (-w,w)])
def controls():
    rng=np.random.default_rng(153901)
    n=32768
    i=rng.uniform(-550000,0,n)
    j=rng.uniform(-130000,130000,n)
    v,u=np.rint(j),np.rint(i)
    x,y=coords(j,i);a,b=coords(v,u)
    assert (abs(a-x)<=cell_error(v,u,.5)+1e-9).all()
    assert (abs(b-y)<=Y/2+1e-9).all()
    assert np.array_equal(np.rint(a/X/np.cos((37-b/111120)*DEG)),v)
    bad_short=abs(a/X/np.cos(DEG*37)-np.rint(a/X/np.cos(DEG*37)))>1e-6
    assert bad_short.sum()>32000
    wrong=rng.permutation(b)
    recovered=a/X/np.cos((37-wrong/111120)*DEG)
    assert (abs(recovered-np.rint(recovered))>1e-6).sum()>32000
    # Rounding versus downward truncation of a latent positive height.
    latent=rng.uniform(400,40000,n)
    assert (abs(latent-np.rint(latent))<=.5).all()
    trunc_fail=(latent-np.floor(latent)>.5).sum()
    assert trunc_fail>15000
    e=rng.uniform(-.5,.5,(n,10))
    v=np.diff(e,axis=1)
    rho=np.corrcoef(v[:,:-1].ravel(),v[:,1:].ravel())[0,1]
    ratio=np.std(v[:,:8].sum(1))/np.std(v[:,0])
    assert abs(rho+.5)<.01 and abs(ratio-1)<.02
    independent=np.diff(rng.uniform(-.5,.5,(n,8,2)),axis=2)[:,:,0]
    false=np.mean(abs(independent.sum(1))>1)
    assert false>.3
    # Perfectly correlated and alternating errors give different extrema.
    assert not np.diff(np.repeat(e[:,0:1],8,axis=1),axis=1).any()
    zig=np.diff(np.tile([-.5,.5],5))
    assert abs(zig).max()==1 and zig[:8].sum()==0
    return dict(n=n,constant_cos_failed=int(bad_short.sum()),
        wrong_latitude_failed=int((abs(recovered-np.rint(recovered))>1e-6).sum()),
        truncation_outside_half_foot=int(trunc_fail),adjacent_correlation=rho,
        integrated_eight_over_one_rms=ratio,independent_outside=float(false))
def data():
    with zipfile.ZipFile('boeing.zip') as z:
        assert len(z.infolist())==10
        assert not z.comment
        for case,ent in enumerate(z.infolist(),1):
            assert ent.filename=='Case %02d.csv'%case
            with z.open(ent) as f:
                header=f.readline().strip()
                assert header==b'Time(sec),X(nm),Y(nm),Alt(ft)'
                a=np.loadtxt(f,delimiter=',')
            assert np.array_equal(a[:,0],np.arange(len(a)))
            yield case,ent,a

def lattice(a,L):
    _,x,y,_=a.T
    f=(L-y/60)*DEG
    return x*1852/(X*np.cos(f)),y*1852/Y
def residual(v):return abs(v-np.rint(v))
def save(tag,rows):
    with open(tag+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:('%.12g'%v if isinstance(v,float) else v) for k,v in r.items()})
def parse_extra(ent):
    raw=ent.extra;types=[]
    while raw:
        tag=int.from_bytes(raw[:2],'little');n=int.from_bytes(raw[2:4],'little')
        types.append(hex(tag));raw=raw[4+n:]
    return ' '.join(types)
def analyze():
    results=controls()
    # Identify the reference parameter from the FIRST nonzero X alone, assuming
    # 1/2^17° longitude and a reference magnitude from 32 to 42 degrees.
    _,_,one=next(data());_,x0,y0,_=one[1]
    roots=[]
    for j in range(1,9):
        cos0=x0*1852/(X*j)
        if 0<cos0<=1:
            angle=np.rad2deg(np.arccos(cos0))+y0/60
            if 32<=angle<=42:roots.append(angle)
    assert len(roots)==1 and abs(roots[0]-37.)<1e-10
    results['reference_parameter_deg']=roots[0]
    rows=[];effects=[];meta=[];sensitivity=[];force=[]
    for case,ent,a in data():
        t,x,y,h=a.T
        j0,i0=lattice(a,round(roots[0]))
        j,i=np.rint(j0),np.rint(i0)
        assert residual(h).max()==0 and residual(j0).max()<1e-9 and residual(i0).max()==0
        for arr in [j,i,h]:assert np.gcd.reduce(abs(np.diff(arr)).astype(int))==1
        # Exact chart round trip, including latitude-coupled horizontal scale.
        gx,gy=coords(j,i)
        assert max(abs(gx-1852*x).max(),abs(gy-1852*y).max())<1e-8
        angle=(37-y/60)*DEG
        ex1=cell_error(j,i,.5);ex2=cell_error(j,i,1.)
        step=X*np.cos(angle)
        assert (angle>.2).all() and (angle<1.).all()
        rows.append(dict(case=case,n=len(t),y_step_m=Y,x_step_min=step.min(),x_step_max=step.max(),
            y_residual_steps=residual(i0).max(),x_residual_steps=residual(j0).max(),z_residual_ft=residual(h).max(),
            x_roundtrip_m=abs(gx-1852*x).max(),x_nearest_err_m=ex1.max(),x_full_err_m=ex2.max(),
            origin_x_m=gx[0],origin_y_m=gy[0],origin_h_ft=h[0],
            odd_x=int((j%2).sum()),odd_y=int((i%2).sum()),odd_z=int((h%2).sum())))
        meta.append(dict(case=case,date='-'.join(map(str,ent.date_time)),creator=ent.create_system,
                extra_types=parse_extra(ent),comment_bytes=len(ent.comment),crc32=hex(ent.CRC)))
        for tag,L in [('frozen',37),('plus_01deg',37.1),('minus_01deg',36.9),('reversed',-37)]:
            jf=x*1852/(X*np.cos(DEG*37)) if tag=='frozen' else lattice(a,L)[0]
            sensitivity.append(dict(case=case,model=tag,failed_rows=int((residual(jf)>1e-6).sum()),n=len(jf),
                median_residual_step=np.median(residual(jf))))
        vx=np.diff(gx);vy=np.diff(gy)
        # A separate local differential coordinate convention on a 60 NM/degree sphere.
        east=X*np.diff(j)*np.cos(.5*(angle[1:]+angle[:-1]))
        az=lambda u:np.degrees(np.arctan2(u,vy))
        ang=abs((az(vx)-az(east)+180)%360-180)
        speed=np.hypot(vx,vy)
        # A 1 s secant and a 2 s centered secant need not agree.
        q=np.diff(h)
        dv=abs(q[1:]-q[:-1])*30.
        final=(3*a[-1,1:3]-4*a[-2,1:3]+a[-3,1:3])*1852/2
        g=9.80665
        xyz=a[:,1:]*[1852.,1852.,Q]
        specific=xyz[-1]-2*xyz[-2]+xyz[-3]+[0.,0.,g]
        # Global per-axis boxes enclose all four coupled angular rounding corners.
        # One fixed-direction altitude floor is a translated interval of width 1.
        for name,w in [('broad_half',[2.,2.,Q/2]),('nearest',[ex1.max(),Y/2,Q/2]),
                   ('nearest_h_full',[ex1.max(),Y/2,Q]),('all_full',[ex2.max(),Y,Q])]:
            margin=4*np.asarray(w)
            least=np.maximum(abs(specific)-margin,0.)
            greatest=abs(specific)+margin
            force.append(dict(case=case,assumption=name,nominal_g=norm(specific)/g,
                      lower_g=norm(least)/g,upper_g=norm(greatest)/g,
                      nominal_vertical_fpm=60*(h[-1]-h[-2]),one_second_error_fpm=120*w[2]/Q,
                      horiz_1s_error_ms=2*np.hypot(w[0],w[1]),
                      horiz_2nd_diff_error_ms2=4*np.hypot(w[0],w[1])))
        effects.append(dict(case=case,constant_lat_change_max_m=abs(X*j*np.cos(37*DEG)-gx).max(),
            chart_vs_local_peak_ms=abs(vx-east).max(),chart_vs_local_last_ms=vx[-1]-east[-1],
            chart_vs_local_heading_max_deg=ang.max(),speed_at_peak_angle_ms=speed[ang.argmax()],
            one_vs_centered_vertical_peak_fpm=dv.max(),one_vs_centered_vertical_p95_fpm=np.percentile(dv,95),
            final_quad_heading_error_2m_deg=np.degrees(np.arcsin(8*np.sqrt(2)/norm(final))),
            final_quad_heading_error_nearest_deg=np.degrees(np.arcsin(4*np.hypot(ex1.max(),Y/2)/norm(final)))))
    for tag,T in [('loads',force),('lattice',rows),('effects',effects),('alternatives',sensitivity),('metadata',meta)]:save(tag,T)
    print(results)
    with open('checks.json','w') as f:json.dump(results,f,indent=2);f.write('\n')
if __name__=='__main__':analyze()
