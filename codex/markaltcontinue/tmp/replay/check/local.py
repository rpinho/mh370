from link import *
from fields import interval,terms,inner,ideal,state,uplink
C=299792458.
R=6.3e6;D=35e6
def region(ep,step=.02):
    x,y=np.meshgrid(np.arange(90.6,94.1,step),np.arange(-37.4,-34.6,step))
    x=x.ravel();y=y.ravel()
    rad=step*np.hypot(96000,112000)/2+.1
    dh=rad*2e6/C+.001
    B=terms(x,y,0.,0,ep)[0]
    m=(B>18400-126-dh)&(B<18400+126+14000*2e6/C+dh)
    return x[m],y[m],rad
def bound(ep,case,step=.02):
    x,y,r=region(ep,step)
    p=history(case)
    ref=np.loadtxt(ROOT/'clock.csv',delimiter=',',skiprows=1)[case-1,1]
    rows=[]
    for m in ('s1','s2','s4','cub','pch'):
        T,U,V,Q,W=interval(p,m)
        ok=(T[:,0]<=ref+60)&(T[:,2]>=ref-60)
        # Inherited coarse screen applied before the site-dependent enclosure.
        from masks import coarse
        ok &= coarse(T,Q,W,U,V,m,ep)
        if step<.01: ok &= (T[:,0]>=303)&(T[:,0]<=303.5)&(m=="s1")
        for j in np.where(ok)[0]:
            wid=float(m[1]) if m.startswith('s') else np.inf
            sep=norm((Q[j]-W[j])[:,:2],axis=-1).max()*1.02+50
            vals=[]
            for k,(q,u,rad) in enumerate(((Q[j],U[j],r),(W[j],V[j],r+sep))):
                h=q[:,2];z=(h.max()+h.min())/2;err=(h.max()-h.min())/2+1
                tu,f,c=terms(x,y,np.full(len(x),z),k,ep)
                if k==0: mask=abs(tu-18400)<=126+(r*1.003+err)*2e6/C+.001
                eps=(norm(state(-30.584+k*8.027,ep)[0]-ideal)+14000)/D
                dh=uplink*((3*rad*eps+err+14000*rad/R)/D+rad*2.6/R*eps)
                dz=uplink*((rad*1.003+err)/D+rad/R)
                de=uplink*85*(rad*1.003+err)/D
                uh=norm(u[:,:2],axis=-1)
                padH=4*np.sqrt(2)/wid+uh*np.deg2rad(.5)
                padZ=.3048/wid
                pad=(norm(c[:,:2],axis=1)[:,None]+dh)*padH+(c[:,2,None]+dz)*padZ
                slack=de+dz*abs(u[:,2])+dh*uh
                vals.append((f[:,None]+c[:,2,None]*u[:,2],(c[:,0]+1j*c[:,1])[:,None],u[:,0]+1j*u[:,1],pad,slack))
            (a,c,u,P,S),(b,d,v,H,L)=vals
            high=a-b+np.maximum(abs(c*u-d*v),abs(c*u.conj()-d*v.conj()))+S+L
            rows.append((m,T[j,0],high[mask].max(),(high+P+H)[mask].max()))
    return rows
if __name__=='__main__':
    rows=[]
    for ep in ('hermite','linear'):
        for i in (4,10):
            full=bound(ep,i)
            assert not any(pad>131.9 and not (i==4 and m=='s1' and 303<=t<=303.5) for m,t,exact,pad in full)
            fine=bound(ep,i,.003) if i==4 else []
            assert len(fine)==(3 if i==4 else 0)
            assert len(full)==(122 if i==4 else 35)
            for m,t,exact,pad in full:
                q=next((z for z in fine if z[:2]==(m,t)),None)
                rows.append(dict(ep=ep,case=i,method=m,lower_time=t,coarse_Hz=pad,
                                 exact_Hz=q[2] if q else exact,padded_Hz=q[3] if q else pad))
            print(ep,i,max(r['padded_Hz'] for r in rows if r['case']==i and r['ep']==ep))
    write('enclosure',rows)
