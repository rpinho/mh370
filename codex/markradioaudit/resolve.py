from gates import *
def localcheck(ep,id,tail,m,bundle,width,step=2,point=None,inspect=False,case=4,filteronly=False):
    # Re-evaluate each unresolved cell on angular sectors around the same forward origin.
    T,Q,V,H,far,dx,dz=bundle
    candidate=diff(ep,case,m,1,bundle,pts[id])>=132-1e-7
    if filteronly and not candidate.any():return candidate
    if not candidate.any():return 0,-np.inf,0
    Q,V=Q[candidate],V[candidate]
    center=pts[id] if point is None else point
    angles=np.arange(0,720,step)
    assert 360%step==0
    sign=np.where(angles<360,1.,-1.)
    yaw=step*np.pi/360
    span=int(m[1]) if m[0]=='s' else np.inf
    L=[];U=[];P=[];F=[];paired=[];uncert=[]
    for i in range(2):
        q=Q[:,i];v=V[:,i]
        qm=np.average(q,axis=1,weights=[1,3,3,1]);vm=np.average(v,axis=1,weights=[1,3,3,1])
        # Absolute component envelopes, no interpolation of link angles.
        pos=vec(angles,sign,qm[:,None,:])
        vel=vec(angles,sign,vm[:,None,:])
        lon,lat,_=g.fwd(*np.broadcast_arrays(*center,np.rad2deg(np.arctan2(pos[...,0],pos[...,1])),size(pos[...,:2])))
        t,b,c=link(ep,i,lon,lat,pos[...,2])
        z=b+dot(c,vel)
        qs=size(qm[:,:2])
        errxy=size(q[...,:2]-qm[:,None,:2]).max(1)
        dh=abs(q[...,2]-qm[:,None,2]).max(1)+1
        dr=tail*(1+1.35*(qs+5)/R)+(yaw+.01)*qs+errxy*1.01+12.01
        dv=size(v[...,:2]-vm[:,None,:2]).max(1)+size(vm[:,:2])*(yaw+np.deg2rad(.5))+4*np.sqrt(2)/span
        dw=abs(v[...,2]-vm[:,None,2]).max(1)+.3048/span
        sat,vs=satellite(ep,i)
        eps=(size(sat-ideal)+14000)/D
        movement=(dr*(1+14000/R)+dh)
        ez=ku*(dr/R+movement/D)
        eh=ku*(dr*((2/D+1.32/R)*eps+14000/(R*D))+dh/D)
        err=(ku*size(vs)*movement/D+ez*(abs(vm[:,2])+dw)+eh*(size(vm[:,:2])+dv))[:,None]+abs(c[...,2])*dw[:,None]+size(c[...,:2])*dv[:,None]
        vc=vec(angles[None,None,:],sign[None,None,:],v[:,:,None,:])
        paired.append(b[:,None]+dot(c[:,None],vc))
        vv=size(v[...,:2]).max(1)
        vz=np.abs(v[...,2]).max(1)
        oh=vv*(yaw+np.deg2rad(.5))+4*np.sqrt(2)/span
        oz=.3048/span
        uncert.append((ku*size(vs)*movement/D+ez*(vz+oz)+eh*(vv+4*np.sqrt(2)/span))[:,None]+abs(c[...,2])*oz+size(c[...,:2])*oh[:,None])
        # Horizontal range derivative bounded by horizontal projection over the enclosing ball.
        hmax=np.sqrt(1-np.maximum(0,(c[...,2]-ez[:,None])/ku)**2)
        errt=(hmax*(1+14000/R)*dr[:,None]+dh[:,None])*2e6/C
        P.append(z-err);F.append(z+err)
        L.append(t-errt);U.append(t+errt)
    # Keep both calibrations and common oscillator, with no assumption on release order.
    a=(paired[0]-paired[1]).max(1)+uncert[0]+uncert[1]
    f1=(P[0]<=210)&(F[0]>=164)&(P[1]<=26)&(F[1]>=-20)
    wlo=np.maximum(17,np.maximum(158-F[0],-20-F[1]))
    whi=np.minimum(130,np.minimum(210-P[0],26-P[1]))
    f2=wlo<=whi
    ok=(f1|f2)&(a>=132-1e-7)
    l1=np.stack(L,axis=-1);u1=np.stack(U,axis=-1)
    for cal,sd in [([18400,18380],[63,43]),([18422,18387],[94,30])]:
        inv=1/np.square(sd)
        for residual in [l1-cal,cal-u1]:
            ok &= np.all(residual<=width*np.array(sd)+1e-7,axis=-1)
            ok &= np.sum(residual*inv,axis=-1)<=width*np.sqrt(inv.sum())+1e-7
    if filteronly:
        candidate[candidate]=ok.any(1)
        return candidate
    if inspect:return candidate,a,L,U,P,F
    return len(Q),a.max(),ok.sum()

def allgates():
    returnrows=[]
    for ep,h,clock,id,width in tests():
        found,top,passed=0,-np.inf,0
        for m in methods:
            base=hulls(4,m,clock,120,contact(h)[1])
            j,t,n=localcheck(ep,id,120,m,base,width,.5)
            found+=j; passed+=n; top=max(t,top)
        returnrows.append(['pull',ep,id,h,clock,width,found,top,passed])
    for ep in ephem:
        for id in pts:
            for tail in ([2000,10120] if id in (671,674,1357) else [2000]):
                found,top,passed=0,-np.inf,0
                for m in methods:
                    base=hulls(4,m,60,tail)
                    j,t,n=localcheck(ep,id,tail,m,base,1,.5)
                    found+=j; passed+=n; top=max(t,top)
                returnrows.append(['free',ep,id,tail,60,1,found,top,passed])
    save('gates','kind ep id contact_or_tail clock width first_stage_left sector_difference survivors',returnrows)
    for mode in ['pull','free']:
        rows=[r for r in returnrows if r[0]==mode]
        print(mode,len(rows),sum(r[-3]>0 for r in rows),sum(r[-1]>0 for r in rows),max(r[-2]for r in rows))
if __name__=='__main__':allgates()

def tiling():
    # Grid of 2 km squares covering the 10.12 km disk plus 5 m slack.
    x,y=np.mgrid[-10000:10001:2000,-10000:10001:2000]
    keep=np.hypot(np.maximum(0,abs(x)-1000),np.maximum(0,abs(y)-1000))<=10120
    x,y=x[keep],y[keep]
    result=[]
    for ep in ephem:
        for id in [671,674]:
            site=pts[id]
            W=0; A=-np.inf
            for dx,dy in zip(x,y):
                origin=g.fwd(*site,np.rad2deg(np.arctan2(dx,dy)),np.hypot(dx,dy))[:2]
                base=hulls(4,'s1',60,10120)
                j,t,n=localcheck(ep,id,1420,'s1',base,2,.5,origin)
                W+=n;A=max(t,A)
            result.append([ep,id,len(x),A,W])
    save('tiles','ep center count upper_Hz survivors',result)
    assert all(row[-2]<132 and row[-1]==0 for row in result)
    print("tile upper",round(max(row[-2]for row in result),6))
if __name__=='__main__':tiling()
