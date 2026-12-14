from resolve import *
def directgrid(id,h,m,pad,sign0):
    # Deliberately vary first-only startup bias. Seek a witness keeping common oscillator across orbits.
    f,v,_=curve(4,m)
    phase,ang=np.meshgrid(np.unique(np.r_[np.arange(303.4,304.366,.02),303.473,303.5,303.973,304.,ref[4]+60]),np.arange(0.,720.,1.))
    theta=ang.ravel()%360
    sign=np.where(ang.ravel()<360,1,-1)
    t=phase.ravel()
    tail=np.zeros(2) if h<0 else contact(h)[1]
    B=[];F=[]
    for ep in ephem:
        for j in [0,1]:
            q=f(t+j*delay)
            q[:,:2]-=tail
            w=v(t+j*delay)+np.array([0,0,(1-2*j)*.3048*pad])
            b,a=direct(ep,j,pts[id],vec(theta,sign,q),vec(theta,sign,w))
            B.append(b);F.append(a)
    F=np.array(F).reshape(2,2,-1)
    B=np.array(B).reshape(2,2,-1)
    worst=np.zeros(len(t))
    for ep in range(2):
        for c,s in [([18400,18380],[63,43]),([18422,18387],[94,30])]:
            u=(B[ep].T-c)/s
            inv=1/np.array(s)
            worst=np.maximum(worst,np.maximum(np.abs(u).max(1),abs(u@inv)/size(inv)))
    # Smallest first excess in the hot branch with common oscillator and per-observation residuals.
    low=np.maximum(17,(-20-F[:,1]).max(0))
    hi=np.minimum(130,(26-F[:,1]).min(0))
    needed=(164-F[:,0]).max(0)-hi
    feasible=(sign==sign0)&(worst<=1)&(low<=hi)&(needed>=0)&(hi+needed<=(210-F[:,0]).min(0))
    if feasible.any():
        i=np.where(feasible,needed,np.inf).argmin()
        return [id,h,m,pad,t[i],theta[i],sign[i],worst[i],hi[i],needed[i],*B[...,i].ravel(),*F[...,i].ravel()]
if __name__=='__main__':
    candidates=[]
    for id in [671,674,1357]:
        for h in [0,10,-1]:
            for m in ['s1','pch','cub']:
                for p in [0,1] if m=='s1' else [0]:
                    for sign0 in [1,-1]:
                        r=directgrid(id,h,m,p,sign0)
                        if r:candidates.append(r)
    save('stress','id height method vertical_pad time angle sign timing_ratio startup extra_first B0L B1L B0H B1H F0L F1L F0H F1H',candidates)
