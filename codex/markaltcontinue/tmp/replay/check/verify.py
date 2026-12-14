from scenarios import *
from local import C,ideal,interval,state,uplink,R,D
from scipy.integrate import cumulative_simpson
from fields import g,frame,vec,unit,dn,ground,terms
def direct(x,y,h,v,j,ep):
    sat,vel=state(-30.584+8.027*j,ep)
    enu=frame(x,y);xyz=vec(x,y,h)
    earth=np.einsum('...j,...jk->...k',v,enu)
    xy=np.einsum('...j,...jk->...k',v[...,:2],enu[...,:2,:])
    dot=lambda a,b:np.sum(a*b,axis=-1)
    B=(norm(sat-xyz,axis=-1)+norm(sat-ground))*2e6/C-495679
    F=112-uplink*(dot(unit(xyz-sat),earth-vel)-dot(unit(vec(x,y,0)-ideal),xy))-dn*dot(unit(sat-ground),vel)
    return B,F
def control():
    rnd=np.random.default_rng(1005410)
    for ep in ('hermite','linear'):
        n=8192
        x=rnd.uniform(90.6,94.1,n);y=rnd.uniform(-37.4,-34.6,n)
        d=rnd.choice([.003,.02],n)*np.hypot(96000,112000)/2+.1
        angle=rnd.uniform(-180,180,n);sgn=rnd.choice([-1,1],n)
        for i,m in [(4,'s1'),(10,'pch')]:
            p=history(i)
            T,U,V,Q,W=interval(p,m)
            choices=rnd.choice(np.where((T[:,0]>=300)&(T[:,0]<=304))[0],n)
            T,U,V,Q,W=[u[choices] for u in (T,U,V,Q,W)]
            sample=rnd.uniform(T[:,0],T[:,2])
            f,v,_,_=curve(p,m)
            sep=norm((Q-W)[...,:2],axis=-1).max(axis=1)*1.02+50
            vals=[];F=[]
            for j,(q,u,r) in enumerate([(Q,U,d),(W,V,d+sep)]):
                z=q[:,:,2];h=(z.max(1)+z.min(1))/2
                err=np.ptp(z,axis=1)/2+1
                B,b,c=terms(x,y,h,j,ep)
                eps=(norm(state(-30.584+8.027*j,ep)[0]-ideal)+14000)/D
                dh=uplink*((3*r*eps+err+14000*r/R)/D+r*2.6/R*eps)
                dz=uplink*((r*1.003+err)/D+r/R)
                de=uplink*85*(r*1.003+err)/D
                speed=norm(u[:,:,:2],axis=2)
                vxy=4*np.sqrt(2)*(m=='s1');vz=.3048*(m=='s1')
                slack=de[:,None]+dz[:,None]*abs(u[:,:,2])+dh[:,None]*speed
                slack+=(vxy+speed*np.deg2rad(.5))*(norm(c[:,:2],axis=1)+dh)[:,None]+((abs(c[:,2])+dz)*vz)[:,None]
                vals.append((b[:,None]+c[:,2,None]*u[:,:,2],(c[:,0]+1j*c[:,1])[:,None],u[:,:,0]+1j*u[:,:,1],slack))
                t=sample+8.027*j;alt=f(t)[:,2]+rnd.uniform(-1,1,n)
                vel=rotate(v(t),angle+rnd.uniform(-.5,.5,n),sgn)
                az=rnd.uniform(0,2*np.pi,n)
                vel+=np.stack([vxy*np.cos(az),vxy*np.sin(az),np.full(n,(-1)**j*vz)],axis=-1)
                xx,yy,_=g.fwd(x,y,rnd.uniform(0,360,n),r)
                bt,fp=direct(xx,yy,alt,vel,j,ep)
                m0,o,co=terms(xx,yy,alt,j,ep)
                assert abs(bt-m0).max()<1e-6 and abs(fp-o-(co*vel).sum(1)).max()<1e-6
                assert (abs(bt-B)<(1.003*r+err)*2e6/C+.001).all()
                F.append(fp)
            (a,c,u,pad),(b,k,w,pad1)=vals
            bound=(a-b+np.maximum(abs(c*u-k*w),abs(c*u.conj()-k*w.conj()))+pad+pad1).max(1)
            gap=bound-F[0]+F[1]
            assert gap.min()>0 and gap.max()<40
            print('enclosed and +40Hz negative',ep,i,m,n,'max excess',round(gap.max(),5))
    n=8192
    common=rnd.uniform(17,130,(n,1))
    extra=rnd.uniform(0,6,n)
    F=np.array([182,-2])-common-rnd.uniform(-28,18,(2,n,2));F[:,:,0]-=extra
    assert np.all(minExtra(F)[0]<=extra+1.e-7)
    assert np.all(minExtra(F[:,:,::-1])[0]>6)
    print('startup injections and reversals',n)
def selected():
    out,fn=profile(roll=2.25,hold=500,step=.025,zoom=zoom)
    end=out['duration']
    T=np.linspace(0,end,120001)
    q=fn(T)
    # Independent Cartesian acceleration, power and displacement quadrature
    x,y,z,v,h,a,d,l,b=q.T
    u=np.stack([np.cos(a)*np.sin(h),np.cos(a)*np.cos(h),np.sin(a)],axis=-1)
    right=np.stack([np.cos(h),-np.sin(h),np.zeros_like(a)],axis=-1)
    above=np.cross(right,u)
    spec=-d[:,None]*u+l[:,None]*(np.sin(b[:,None])*right+np.cos(b[:,None])*above)
    acc=spec-[0,0,G]
    assert norm(acc[0]-a0)<1.e-8
    def integrate(q):return cumulative_simpson(q,x=T,axis=0,initial=0)
    velocity=v0+integrate(acc)
    path=[0,0,H]+integrate(velocity)
    dv=np.max(norm(velocity-u*v[:,None],axis=-1))
    dr=np.max(norm(path-q[:,:3],axis=-1))
    power=np.einsum('ij,ij->i',spec,u*v[:,None])
    assert max(norm(spec,axis=-1))/G<2.5 and power.max()<0 and min(l)>0
    assert min(z-30*abs(np.sin(b)))>=9.999999 and min(v)>90
    assert dv<.005 and dr<.5
    print('Cartesian errors m/s and m',round(dv,7),round(dr,6))
    print('peak load g, min lift and maximum specific power',round(max(norm(spec,axis=-1))/G,7),round(min(l),6),round(power.max(),6))
    print('min speed, peak height, seconds below 100m',round(min(v),6),round(max(z),6),round(np.mean(z<100)*end,6))
    print('selected endpoint',out)
    t0=np.unique(np.r_[np.arange(0,8,.125),np.arange(8,end,1),end])
    np.savetxt('trajectory.csv',np.c_[t0,fn(t0)],delimiter=',',header='t,x,y,z,v,heading,climb,drag,lift,bank',comments='',fmt='%.9f')
    q=np.load('../../markwide/src/dhj0valid_enclosed.npz')['witness']
    row=int((-32.61-site[1])/.000225);col=int((site[0]-84.98)/.000275)
    assert ((q[:,0]==1005)&(q[:,1]==row)&(q[:,2]<=col)&(q[:,3]>col)).any()
    assert abs(site[0]-(84.98+(col+.5)*.000275))<1e-9 and abs(site[1]-(-32.61-(row+.5)*.000225))<1e-9
    t=409.5;angle=110.
    P,V=source('s2')(np.array([t,t+8.027]))
    P-=np.array([out['x'],out['y'],0])
    P=rotate(P,angle);V=rotate(V,angle)
    B,F=raw(source('s2'),np.array([t]),np.array([angle]),np.array([1]),out)
    rows=[]
    for n,ep in enumerate(['hermite','linear']):
        for j in range(2):
            pos=g.fwd(*site,np.degrees(np.arctan2(*P[j,:2])),norm(P[j,:2]))
            bt,hz=direct(*pos[:2],P[j,2],V[j],j,ep)
            assert abs(bt-B[n,0,j])<1e-6 and abs(hz-F[n,0,j])<1e-6
            residual=[182,-2][j]-hz
            assert -28<residual<18 and abs(margins(B)).max()<1
            rows.append(dict(orbit=ep,time=t+j*8.027,lon=pos[0],lat=pos[1],height=P[j,2],BTO=bt,BFO=hz,
                            frequency_error=residual,worst_normalized_timing=abs(margins(B[n,0])).max()))
    write('witness',rows)
    rows=[]
    for f in [.5,1,2]:
        for roll in [1.8,2.25,2.5]:
            z,trace=profile(roll=roll,hold=500,step=.2,beta=2.5e-5*f,eta=40*f,zoom=zoom)
            if not z.get('contact',False):
                rows.append(dict(scale=f,roll=roll,distance=z['dist'],z='speed cutoff',joint=False))
                continue
            B,F=raw(source('s2'),np.array([t]),np.array([angle]),np.array([1]),z)
            rows.append(dict(scale=f,roll=roll,distance=z['dist'],z=abs(margins(B)).max(),
                             joint=bool((abs(margins(B)).max()<1)&(abs([187,3]-F).max()<23))))
    write('sensitivity',rows)
    # Separate alteration to the first-only startup budget with no changes to chart heights
    rows=[]
    for ft in [0.,.499]:
        b,f=raw(source('pch',ft),np.array([303.5]),np.array([145.]),np.array([1]),out)
        extra,common=minExtra(f)
        adj=69.3 if ft==0 else 71.
        ds=9.9 if ft==0 else 6.55
        res=[182,-2]-f[:,0]-[adj+ds,adj]
        assert res.min()>-28 and res.max()<18 and abs(margins(b)).max()<1
        rows.append(dict(rounding_ft=ft,t=303.5,yaw=145,normalized_time=abs(margins(b)).max(),least_extra=extra[0],
                     common=adj,extra=ds,hermite_err0=res[0,0],hermite_err1=res[0,1],linear_err0=res[1,0],linear_err1=res[1,1]))
    write('altered',rows)
if __name__=='__main__':control();selected()
