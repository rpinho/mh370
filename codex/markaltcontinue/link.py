from recovery import *
sys.path.insert(0,str(ROOT.resolve()))
from fields import exact,rotate,curve,margins
site=(92.4070625,-35.8235625)
def source(model,ft=0):
    p=history(4)
    if ft:
        for j in range(2):
            p[302+8*j:306+8*j,2]+=.3048*ft*(-1)**j*np.array([1,-1,1,-1])
        assert (np.round(p[:,2]/.3048)==np.round(history(4)[:,2]/.3048)).all()
    f,v,_,_=curve(p,model)
    return lambda t:(f(t)-[p[-1,0],p[-1,1],0],v(t))
def raw(fn,T,theta,sign,out,pos=site,yaw=(0.,0.)):
    p,v=fn(T[:,None]+[0,8.027])
    p=p-np.array([out['x'],out['y'],0])
    B,F=np.stack([exact(*pos,rotate(p,theta[:,None],sign[:,None]),rotate(v,theta[:,None]+np.array(yaw),sign[:,None]),ep)
                  for ep in ('hermite','linear')],1)
    return B,F
def minExtra(F):
    low=([164,-20]-F).max(0)
    high=([210,26]-F).min(0)
    common=np.minimum(high.min(-1),130)
    extra=np.maximum(0,low[:,0]-common)
    can=(common>=17)&(common>=low[:,1])&(common+extra<=high[:,0]+1e-8)
    cold=((low<=0)&(high>=0)).all(-1)
    return np.where(cold,0,np.where(can,extra,np.inf)),np.where(cold,0,common)
def rank(fn,out,t,angles,signs,scale=1):
    tt,aa,ss=(v.ravel() for v in np.meshgrid(t,angles,signs))
    B,F=raw(fn,tt,aa,ss,out)
    z=abs(margins(B)).max((0,2,3))
    extra,common=minExtra(F)
    q=np.where(z<=scale,extra,np.inf);i=q.argmin()
    if not np.isfinite(q[i]):return None
    return dict(t=tt[i],theta=aa[i],mirror=ss[i],z=z[i],extra=q[i],common=common[i],hits=int((q<=6).sum()),
                b0=B[0,i,0],b1=B[0,i,1],f0=F[0,i,0],f1=F[0,i,1])
if __name__=='__main__':
    rows=[]
    for tau in [80,100,120,140,160,180,200]:
        out,_=profile(hold=tau,step=.4)
        print('L',tau,out['dist'])
        for m,ft in [('pch',.499),('pch',0),('s1',0),('s2',0)]:
            fn=source(m,ft)
            for j,T in enumerate([np.array([303.5]),np.arange(406,415,.25)]):
                if j==1 and ft:continue
                r=rank(fn,out,T,np.arange(0,360,.1 if j==0 else 1),[-1,1])
                print(m,ft,j,r and (round(r['extra'],3),r['theta'],r['mirror'],r['t'],r['hits']))
