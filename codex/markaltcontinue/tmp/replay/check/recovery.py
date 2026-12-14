from terminal import *
H,v0,a0=state(4)
speed,hdg,climb,D0,L0,b0=fields(v0,a0)
initial=np.array([0.,0.,H,speed,hdg,climb])
def rhs(y,D,L,bank):
    v,phi,gamma=y[3:]
    u=v*np.cos(gamma)
    return np.array([u*np.sin(phi),u*np.cos(phi),v*np.sin(gamma),-D-G*np.sin(gamma),
         L*np.sin(bank)/u,(L*np.cos(bank)-G*np.cos(gamma))/v])
def loads(t,y,beta,eta,roll):
    speed=y[3];A=beta*speed**2;B=eta/speed**2
    f=min(t/.20,1)
    A=f*A+(1-f)*D0;B=f*B
    cap=2.49*G
    h=1+2*A*B
    peak=np.sqrt(2*(cap**2-A**2)/(h+np.sqrt(h*h+4*B*B*(cap**2-A**2))))
    L=L0+(peak-L0)*f
    return A+B*L**2,L,b0*max(0,1-t/roll)
def profile(beta=2.5e-5,eta=40.,roll=1.8,hold=60.,step=.1,zoom=None):
    def end(t,y):return y[5]+.01
    end.terminal=True
    def fly(t,y):return rhs(y,*loads(t,y,beta,eta,roll))
    def ode(field,span,init,events=None):
        q=solve_ivp(field,span,init,method='DOP853',rtol=2e-11,atol=1e-12,events=events,max_step=step,dense_output=True)
        assert q.success
        return q
    q=ode(fly,(0,8),initial,end)
    t=q.t[-1];y=q.y[:,-1]
    assert t>roll and abs(y[5]+.01)<1e-8
    w0=fly(t,y)[5];u=.02/w0
    def load2(t,y):
        w=w0*max(0,1-t/u)
        L=y[3]*w+G*np.cos(y[5])
        return beta*y[3]**2+eta*(L/y[3])**2,L,0.
    r=ode(lambda t,y:rhs(y,*load2(t,y)),(0,u),y)
    g=r.y[:,-1]
    assert abs(g[5])<1e-9
    def load3(t,y):
        w=-min(.008,.006*max(t-hold,0))
        if zoom is not None:
            angle,plateau,sink=zoom
            a=t-10-plateau
            w=angle*np.pi/20*np.sin(np.pi*t/10) if t<=10 else (-(angle+sink)*np.pi/40*np.sin(np.pi*a/20) if 0<a<20 else 0.)
        L=y[3]*w+G*np.cos(y[5])
        return beta*y[3]**2+eta*(L/y[3])**2,L,0.
    def floor(t,y):return y[2]-10
    floor.terminal=True
    def slow(t,y):return y[3]-90
    slow.terminal=True
    def evalPart(ts,ys,fn):
        return np.array([fn(t,y) for t,y in zip(ts,ys.T)])
    pad=np.linspace(0,t,201)
    clearance=q.sol(pad)[2]-30*np.abs(np.sin(b0*np.maximum(0,1-pad/roll)))
    out=dict(beta=beta,eta=eta,roll=roll,hold=hold,pullout=g[2],clearance=min(g[2],clearance.min()))
    if out['clearance']<10:return out,None
    h=ode(lambda t,y:rhs(y,*load3(t,y)),(0,hold+15),g,[floor,slow])
    z=h.y[:,-1]
    tt=t+u+h.t[-1]
    assert abs(z[2]-10)<1e-6 or abs(z[3]-90)<1e-6
    out.update(x=z[0],y=z[1],dist=norm(z[:2]),contact=bool(z[2]<10.001),
        duration=tt,speed=z[3],end_height=z[2],heading=np.degrees(z[4]))
    def trace(T):
        p=np.atleast_1d(T)
        output=np.zeros((len(p),9))
        for mask,offset,fn,sol in [(p<t,0,lambda t,y:loads(t,y,beta,eta,roll),q),((p>=t)&(p<t+u),t,load2,r),(p>=t+u,t+u,load3,h)]:
            if not mask.any():continue
            ts=p[mask]-offset;ys=sol.sol(ts)
            output[mask,:6]=ys.T;output[mask,6:]=evalPart(ts,ys,fn)
        return output
    return out,trace
if __name__=='__main__':
    rows=[]
    for f in [.5,1,2]:
        for roll in (1.,1.4,1.8,2.,2.25,2.5,3.):
            z,_=profile(beta=2.5e-5*f,eta=40*f,roll=roll,hold=260,step=.25)
            print(z)
            rows.append(z)
    write('pullouts',rows)
