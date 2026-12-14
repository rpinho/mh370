import csv
import numpy as np
from scipy.optimize import brentq
import model as m

np.set_printoptions(precision=10,suppress=True)
def write(name,header,rows):
    with open(name+'.csv','w') as fp:
        c=csv.writer(fp,lineterminator='\n')
        c.writerow(header.split())
        for row in rows:c.writerow([f'{x:.10f}' if isinstance(x,(float,np.floating)) else x for x in row])

base=m.predict(m.LON,m.LAT)
J=m.jac(.05)
normal=m.direction(J[0,0])
tangent=np.r_[-normal[1],normal[0]]
axes=np.stack((tangent,normal),axis=1)
def chart(s,n):
    return m.en(tangent[0]*s+normal[0]*n,tangent[1]*s+normal[1]*n)
slope=m.norm(J[0,0])
def n0(s,sea=False):
    bt=m.first(m.LON,m.LAT,sea)
    off=np.zeros_like(s,dtype=float)
    for i in range(6):
        diff=m.first(*chart(s,off),sea)-bt
        off=off-diff/slope
    assert np.max(abs(diff))<1e-7
    return off
def curve(s,n=0.,mode='first'):
    if mode=='straight':return chart(s,n)
    return chart(s,n0(s,mode=='sea')+n)
def inside(x,y):
    t,f=m.slack(m.predict(x,y))
    return min(t,f)
def acceptance(t,f):
    return np.stack([t>=0,f>=0,(t>=0)&(f>=0),(t>=0)&(f>=1),(t>=0)&(f>=-1)],axis=-1)
kinds=['timing','frequency','joint','tight1','wide1']
def local():
    for h in (.5,.1,.01,.005):
        other=m.jac(h)
        gap=np.max(abs(other-J),axis=(0,1,2))
        print('Jacobian max error vs central step 50m',h,gap)
        assert gap<2e-7
    print('origin time and frequency inclusive startup, obs minus predicted Hz',base,m.observed-base[:,2:])
    print('axes EN columns s,n',axes)
    print('EN derivatives',J)
    K=J@axes
    print('sn derivatives',K)
    print('differences second minus first',K[:,1::2]-K[:,::2])
    for id,scale in enumerate([m.scale[0],m.scale[1]]):
        z=K/np.r_[scale,23,23][None,:,None]
        sv=np.linalg.svd(z,compute_uv=False)
        print('scale',scale,'singular values/km',sv,'condition',sv[:,0]/sv[:,1])
    print('Anchor margins [timing,Hz]',m.slack(base))
    rows=[]
    for r in [.12,1,5,10,25,50,100,200]:
        a=np.deg2rad(np.arange(3600)/10)
        s,n=r*np.cos(a),r*np.sin(a)
        delta=m.predict(*chart(s,n))-base
        approx=np.einsum('mij,jk->kmi',K,[s,n])
        da=np.max(abs(delta),axis=(0,1))
        err=np.max(abs(delta-approx),axis=(0,1))
        rows.append([r,*da,*err])
        print('Radius km/max changes us,Hz/max nonlinear residual',r,da,err)
    write('circles','radius dt1 dt2 df1 df2 residual_t1 residual_t2 residual_f1 residual_f2',rows)
def cuts():
    rows=[]
    for mode in ['first','straight','sea','normal']:
        grid=np.arange(-800,801)*.25 if mode!='normal' else np.arange(-600,601)*.025
        def coords(g):
            if mode=='normal':return chart(0,g)
            return curve(g,mode=mode)
        p=m.predict(*coords(grid));t,f=m.slack(p)
        for k,ok in enumerate(acceptance(t,f).T):
            def g(z):
                u,v=m.slack(m.predict(*coords(z)))
                return [u,v,min(u,v),min(u,v-1),min(u,v+1)][k]
            a=[brentq(g,grid[i],grid[i+1],xtol=1e-8) for i in np.where(ok[1:]!=ok[:-1])[0]]
            if ok[0]:a.insert(0,grid[0])
            if ok[-1]:a.append(grid[-1])
            print('cut',mode,kinds[k],np.round(a,7))
            for lo,hi in np.reshape(a,(-1,2)):
                rows.append([mode,kinds[k],lo,hi])
        v=abs(p-base)
        for r in (.12,1,5,10,25,50,100,200):
            if r>grid[-1]:continue
            z=m.predict(*coords(np.array([-r,r])))-base
            print(mode,'max change at ±',r,np.max(abs(z),axis=(0,1)))
    write('cuts','line gate lo_km hi_km',rows)
def cross():
    # Sampled normal sweep with scalar refinement at selected sections.
    rows=[]
    loc=[]
    S=np.arange(-800,801)*.25
    off=n0(S)
    N=np.arange(-600,601)*.025
    for i in np.arange(0,len(S),32):
        ss=S[i:i+32]
        rr=off[i:i+32]
        s,n=np.broadcast_arrays(ss[:,None],N)
        X,Y=chart(s,n+rr[:,None])
        p=m.predict(X,Y)
        t,f=m.slack(p)
        ok=acceptance(t,f)
        # Bracket individual gate crossings and intersect estimated intervals.
        # Use continuous threshold crossings every 25 km, and sampled counts otherwise.
        for j,k in enumerate(ss):
            q=ok[j]
            passing=N[q[:,2]]
            lo,hi=(passing[0],passing[-1]) if len(passing) else (None,None)
            rows.append([k,rr[j],*q.sum(axis=0),lo,hi,np.max(f[j]),np.max(f[j][t[j]>=0])])
            if k%25==0:
                def gate(z,idx):
                    return m.slack(m.predict(*chart(k,rr[j]+z)))[idx]
                spans=[]
                for idx,flag in enumerate(q.T[:2]):
                    roots=[brentq(gate,N[b],N[b+1],args=(idx,),xtol=1e-8) for b in np.where(flag[:-1]!=flag[1:])[0]]
                    if flag[0]:roots.insert(0,N[0])
                    if flag[-1]:roots.append(N[-1])
                    assert len(roots) in (0,2)
                    spans.append(roots if roots else [None,None])
                ends=[max(a for a,b in spans),min(b for a,b in spans)] if all(a is not None for a,b in spans) else [None,None]
                if ends[0] is not None and ends[0]>ends[1]:ends=[None,None]
                print('xsection',k,'off',round(rr[j],4),'spans',spans,'joint',ends)
                if ends[0] is not None:
                    x,y=chart(k,rr[j]+np.mean(ends))
                    assert inside(x,y)>=0
                    print('midpoint',float(x),float(y),m.slack(m.predict(x,y)))
                loc.append([k,rr[j],*spans[0],*spans[1],*ends])
    write('sweep','s n0 timing frequency joint tight1 wide1 first_n last_n best_freq_slack best_freq_at_timing',rows)
    write('sections','s n0 tmin tmax fmin fmax min max',loc)
    for j,key in enumerate(kinds):
        count=np.array([r[2+j] for r in rows])
        print('sampled',key,'pass',sum(count),'of',len(S)*len(N),'s range',S[count>0][[0,-1]] if sum(count) else None)
def witnesses():
    a=np.load('../../markwide/src/dhj0valid_enclosed.npz')['witness']
    part=a[a[:,0]==1005,1:].astype(int)
    row,left,right=part.T
    total=(right-left).sum()
    assert total==1202534
    idx=np.repeat(np.arange(len(row)),right-left)
    c=left[idx]+np.arange(total)-np.r_[0,np.cumsum(right-left)][idx]
    X=84.98+(c+.5)*.000275;Y=-32.61-(row[idx]+.5)*.000225
    az,_,dist=m.G.inv(np.full_like(X,m.LON),np.full_like(X,m.LAT),X,Y)
    s,n=axes.T@np.array([np.sin(np.radians(az)),np.cos(np.radians(az))])*dist/1000
    t,f=np.hstack([m.slack(m.predict(X[i:i+65536],Y[i:i+65536])) for i in range(0,total,65536)])
    assert dist.min()<1e-5 and f[dist.argmin()]>0 and t[dist.argmin()]>0
    flags=acceptance(t,f)
    rows=[];ex=[]
    for r in (.12,1,5,10,25,50,100,200):
        use=dist<=r*1000
        rows.append([r,use.sum(),*flags[use].sum(axis=0)])
        print('Witnesses',rows[-1])
    for j,key in enumerate(kinds):
        z=flags[:,j]
        if z.any():
            print('witness pass ranges',key,'s',s[z].min(),s[z].max(),'n',n[z].min(),n[z].max(),'max radius',dist[z].max()/1000)
            for mode,score in [('farthest_pass',dist),('nmax',n),('nmin',-n),('smin',-s),('smax',s),('closest_fail',-dist)]:
                mask=~z if mode=='closest_fail' else z
                if not mask.any():continue
                i=np.where(mask,score,-np.inf).argmax()
                ex.append([key,mode,X[i],Y[i],s[i],n[i],dist[i]/1000,t[i],f[i]])
    write('witness','radius_km total timing frequency joint tight1 wide1',rows)
    write('examples','gate example lon lat s n_chart radius timing_slack frequency_slack',ex)
if __name__=='__main__':
    local();cuts();cross();witnesses()
