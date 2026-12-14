from gates import *
import sys,os
def run():
    # Secondary comparison only. The continuous bounds never import the audited code.
    saveat=Path.cwd()
    sys.path.insert(0,str(src.resolve()))
    profile={h:contact(h)[1] for h in [0,10]}
    os.chdir(src)
    import pullout as target
    rows=[]
    q=dict(target.data())[4]
    f,v,*_=target.curve(q,'pch')
    t=303.5
    for id,theta,startup in [(671,157.,73.3),(674,153.,72.8)]:
        for h in [0,10]:
            shift=target.profile(h)
            assert size(shift-profile[h])<1.e-6
            for ep in ephem:
                times=np.array([t,t+delay])
                vel=target.rotate(v(times),theta)
                pos=f(times)
                pos[:,:2]-=q[-1,:2]+shift
                pos=target.rotate(pos,theta)
                BFO=[];BTO=[]
                for i in range(2):
                    x,y=pts[id]
                    u,w,_=g.fwd(x,y,np.degrees(np.arctan2(*pos[i,:2])),size(pos[i,:2]))
                    b,f0,c=target.terms(u,w,pos[i,2],i,ep)
                    BTO.append(b)
                    BFO.append(f0+dot(vel[i],c))
                BTO=np.array(BTO);BFO=np.array(BFO)
                errors=np.array([182,-2])-BFO-startup-[9.75,0.]
                timing=abs(target.margins(BTO)).max()
                original=target.freq(BFO,BFO)
                if h in (0,10):
                    assert timing<=1 and errors.min()>-28 and errors.max()<18 and original>0
                rows.append([id,h,ep,t,theta,startup,9.75,*BTO,*BFO,*errors,timing,original])
    os.chdir(saveat)
    save('direct','id height ep time theta startup extra_first B0 B1 F0 F1 err0 err1 timing_max original_rejection',rows)
if __name__=='__main__':run()
