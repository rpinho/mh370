import numpy as np,zipfile
from numpy.linalg import norm
import csv
g=9.80665
z=np.array([0.,0.,1.])
def terminal():
    with zipfile.ZipFile('boeing.zip') as f:
        d=np.loadtxt(f.open('Case 04.csv'),delimiter=',',skiprows=1)
        assert np.all(np.diff(d[:,0])==1)
    x=d[:,1:]*[1852,1852,.3048]
    return x[-1,2],(3*x[-1]-4*x[-2]+x[-3])/2,x[-1]-2*x[-2]+x[-3],x[-1]-x[-2]
def az(p):return np.rad2deg(np.arctan2(p[0],p[1]))
def turn(p,r):return (az(p)-az(r)+180)%360-180
def save(name,rows):
    with open(name+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:'%.8f'%v if isinstance(v,float) else v for k,v in row.items()})

def controls():
    rng=np.random.default_rng(30071)
    n=8192;m=24
    t=rng.uniform(.1,35,n)
    K=rng.uniform(1.,5.,n)*g
    # Arbitrary piecewise constant forces, plus paths saturating the moment disk.
    a=rng.normal(size=(n,m,3));a/=norm(a,axis=2,keepdims=True)
    a[n//2:]=a[n//2:,0:1,:]
    a*=K[:,None,None]
    dt=t/m
    x=np.zeros((n,3));v=x.copy()
    for j in range(m):
        x+=v*dt[:,None]+.5*a[:,j]*dt[:,None]**2
        v+=a[:,j]*dt[:,None]
    check=np.einsum('nkj,k->nj',a,np.arange(m-.5,0,-1))*dt[:,None]**2
    assert abs(check-x).max()<1e-8
    assert np.all(norm(x,axis=1)<=K*t*t/2+1e-8)
    assert np.all(norm(v,axis=1)<=K*t+1e-8)
    assert np.all(norm(x[n//2:]*1.001,axis=1)>K[n//2:]*t[n//2:]**2/2)
    assert np.all(norm(v[n//2:]*1.001,axis=1)>K[n//2:]*t[n//2:])
    # Integrated vertical moment dual bound for terminal velocity.
    b=abs(x[:,2])/(K*t*t)
    assert np.all(norm(v[:,:2],axis=1)<=K*t*velocity_bound(b)+1e-8)
    # Independent random disk membership / conditional angle checks.
    c=rng.uniform(50,500,n);r=rng.uniform(10,450,n);q=rng.uniform(0,2*np.pi,n)
    p=np.c_[c+r*np.cos(q),r*np.sin(q)]
    L=norm(p,axis=1)
    degree=np.degrees(abs(np.arctan2(p[:,1],p[:,0])))
    assert np.all(degree<=cone(c,r,L)+1e-6)
    # Independent conditional-angle challenge over unknown disk center c.
    cm=c*rng.uniform(.1,1,n);cM=c*rng.uniform(1.,2.,n)
    Lmin=L*rng.uniform(.1,1,n)
    best=np.clip(np.sqrt(np.maximum(Lmin**2-r**2,0)),cm,cM)
    assert np.all(degree<=cone(best,r,Lmin)+1e-6)
    print('checks',n,'force histories and endpoint disk constraints,',n//2,'over-bound negatives')

def velocity_bound(b):
    # Integrate sqrt(1+lambda^2 u^2) from 0 to 1 and use the vertical moment.
    ub=np.ones_like(b)
    for l in [.05,.1,.2,.3,.4,.5,.7,1.,1.25,1.5,2.,3.,4.,6.,10.,20.,50.,100.]:
        ub=np.minimum(ub,.5*(np.sqrt(1+l*l)+np.arcsinh(l)/l)-l*b)
    return ub+1e-10

def cone(c,r,L=0):
    # Point at distance >= L in disk radius r centered on positive axis at c.
    # If origin is outside, tangent sets the limiting angle. If L
    # excludes the tangent point, evaluate the circle at distance L.
    rho=np.maximum(np.sqrt(np.maximum((c-r)*(c+r),0)),L)
    cosine=(rho**2+c*c-r*r)/(2*np.maximum(rho*c,1e-14))
    limited=np.degrees(np.arccos(np.clip(cosine,-1,1)))
    return np.where((rho==0)|(c<=0),180.,limited)+1e-7

def envelope(tag,K,H,v,sec):
    s=norm(v);u=norm(v[:2]);d=-v[2]
    if tag=='nominal':
        return H,H,u,u,d,d,s,0.
    ang=np.arctan2(d,u)
    l=ang-np.deg2rad(5);r=ang+np.deg2rad(5)
    u0=.98*s*np.cos(r);u1=1.02*s*np.cos(l)
    d0=.98*s*np.sin(l);d1=1.02*s*np.sin(r)
    yaw=5.
    if tag=='secant':
        # Require the cap through the final observed second too, and allow
        # +/-0.5 m coordinate error at either endpoint of the secant.
        m=norm(sec[:2]);a=K/2+np.sqrt(2)
        u0=max(u0,m-a);u1=min(u1,m+a)
        d0=max(d0,-sec[2]+g/2-K/2-1);d1=min(d1,-sec[2]+g/2+K/2+1)
        yaw=min(yaw,abs(turn(v,sec))+np.degrees(np.arcsin(a/m)))
    return H-15,H+15,u0,u1,d0,d1,s*1.02,yaw

def outer():
    H,v,a,sec=terminal()
    rows=[]
    for tag in ('nominal','secant','broad'):
        for cap in (2.,2.48,2.5,3.,5.):
            K=cap*g
            h0,h1,u0,u1,d0,d1,s,yaw=envelope(tag,K,H,v,sec)
            speed=np.sqrt(s*s+2*g*h1)
            # First positive root protects against a late fictitious solution after crossing.
            disc=d0*d0-2*(K-g)*h1
            deadline=(2*h1/(d0+np.sqrt(disc))) if disc>=0 else np.inf
            t=np.arange(1,60001)*.001;l=np.maximum(t-.001,1e-9)
            ratio=lambda w,d,h:(g/2+d/w-h/w**2)/K
            lower=np.minimum(ratio(l,d0,h1),ratio(t,d0,h1))-1e-11
            upper=ratio(np.clip(2*h0/d1,l,t),d1,h0)+1e-11
            b=np.maximum(0.,np.maximum(lower,-upper))
            viable=(l<=deadline+1e-10)&(b<=.5)
            R=K*t*t*np.sqrt(np.maximum(.25-b**2,0))+1e-6
            c=u0*l;C=u1*t
            V=K*t*velocity_bound(b)+1e-6
            # Intersect individual contact constraints with every earlier
            # non-penetration constraint, integrating horizontal velocity error.
            # At prefix p, the horizontal velocity change cannot exceed K*p
            # minus penalty. Carry each penalty forward by the acceleration cap.
            b0=np.clip(ratio(l,d0,h1)-1e-11,0,.5)
            penalty=np.maximum.accumulate(np.maximum(0,K*l*(1-velocity_bound(b0))))
            V=np.minimum(V,K*t-penalty+1e-6)
            R=np.minimum(R,.5*K*t*t-np.cumsum(penalty)*.001+1e-5)
            distance=np.minimum(speed*t,C+R)
            for Tmax in (3,5,8,10,12,16,20,30,60):
                mask=viable&(t<=Tmax+1e-9)
                if not mask.any():continue
                def ang(x):return min(180.,float(np.max(x))+yaw)
                r=dict(model=tag,cap_g=cap,horizon=Tmax,latest_s=t[mask].max(),
                       max_distance=distance[mask].max(),max_abs_lateral=np.minimum(distance,R+C*np.sin(np.deg2rad(yaw)))[mask].max(),
                       heading_deg=ang(cone(u0,V[mask])),bearing_deg=ang(cone(c[mask],R[mask])))
                for L in [2000,3000]:
                    ok=mask&(distance>=L)
                    # Minimize cosine over possible center positions c to C and distances >=L.
                    mid=np.clip(np.sqrt(np.maximum(L*L-R[ok]**2,0)),c[ok],C[ok])
                    r['bearing_if_%dm'%L]=ang(cone(mid,R[ok],L)) if ok.any() else 'excluded'
                rows.append(r)
    save('outer',rows)
if __name__=='__main__':
    controls();outer()
