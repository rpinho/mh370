from plume import *
from tests import test
from concurrent.futures import ProcessPoolExecutor
q=np.array([tr.coords[next(i for i,r in enumerate(tr.obs) if r['id']==key)] for key in ['PHR4_02','PHR4_03','PHR4_04','PHR4_05']])
assert abs(diameter(q)-251.3)<.2 and abs(diameter(q[1:])-67.1)<.2
def back(case):
    tag,t=case
    k=np.column_stack([np.repeat([0.,.012,.03],4),np.zeros(12)])
    obs=np.tile(q,(3,1))
    ts,history=run(tag,obs,k,t,start,h=.5,track=True)
    r=history[-1];fine=run(tag,obs,k,t,start,h=.25)
    ret=run(tag,fine,k,start,t,h=.25)
    assert np.isfinite(fine).all()
    out=[]
    for j in range(3):
        ix=slice(4*j,4*j+4)
        z=fine[ix]
        out.append(dict(tag=tag,t=t,k=k[ix][0,0],x=z[:,0].mean(),y=z[:,1].mean(),
            diameter=diameter(z),three=diameter(z[1:]),widest=diameter(history[:,ix,:]).max(),
            fine_m=tr.dist(r[ix],z).max()*1000,reversal_m=tr.dist(ret[ix],q).max()*1000))
    return out
def fit(item):
    tag=item['tag'];center=np.array([item['x'],item['y']]);other='R2' if tag=='R1' else 'R1'
    full=np.tile(center,(5,1))
    offsets=np.array([[0,0],[1000,0],[-1000,0],[0,1000],[0,-1000]])
    origins=move(full,offsets)
    base=np.array([.012,0.])
    factors=[]
    for e in [1.e-5,.0001,.001]:
        for v in ([e,0],[0,e]):factors.extend([base-.5*np.array(v),base+.5*np.array(v)])
    trial=run(tag,np.tile(center,(12,1)),np.array(factors),h=.25)
    v=offset(trial[::2],trial[1::2]).reshape((3,2,2))
    a=v[0].T/1.e-5;sv=np.linalg.svd(a,compute_uv=False)
    print(tag,'leverage',sv,'condition',sv[0]/sv[1],flush=True)
    sep=[dict(tag=tag,difference=e,down_m=np.linalg.norm(d[0]),cross_m=np.linalg.norm(d[1])) for e,d in zip([.00001,.0001,.001],v)]
    p=np.repeat(origins,4,axis=0);target=np.tile(q,(5,1));k=np.tile(base,(20,1))
    for j in range(5):
        step=1e-5
        variants=k[:,None]+step*np.array([[0,0],[1,0],[-1,0],[0,1],[0,-1]])
        z=run(tag,np.repeat(p,5,axis=0),variants.reshape(-1,2),h=.25).reshape(-1,5,2)
        residual=offset(z[:,0],target)
        jac=np.stack([offset(z[:,2],z[:,1]),offset(z[:,4],z[:,3])],axis=2)/(2*step)
        k+=np.linalg.solve(jac,residual[...,None])[:,:,0]
        if np.max(np.linalg.norm(residual,axis=1))<.01:break
    hit=run(tag,p,k,h=.25);half=run(tag,p,k,h=.125)
    cross=run(other,p,k,h=.25)
    geo=run(tag,p,k,h=.125,geo=True)
    fits=[]
    for i in range(5):
        ix=slice(4*i,4*i+4)
        fits.append(dict(tag=tag,dx=offsets[i,0],dy=offsets[i,1],down_min=min(k[ix,0]),down_max=max(k[ix,0]),cross_min=min(k[ix,1]),cross_max=max(k[ix,1]),
         max_fit_m=1000*tr.dist(hit[ix],q).max(),fine_m=1000*tr.dist(half[ix],q).max(),geo_m=1000*tr.dist(geo[ix],q).max(),
         transfer_m=1000*tr.dist(cross[ix],q).mean(),transfer_diameter=diameter(cross[ix])))
    return fits,sep,[dict(tag=tag,x=x[0],y=x[1],point=j%4+2,down=w[0],cross=w[1])for j,(x,w) in enumerate(zip(p,k))]
if __name__=='__main__':
    test()
    with ProcessPoolExecutor(3) as pool:
        out=sum(pool.map(back,[(tag,t) for tag in R for t in (362.,364.,366.)]),[])
        write('reverse',out)
        chosen=[r for r in out if r['t']==364 and r['k']==.012]
        print(chosen,flush=True)
        results=list(pool.map(fit,chosen))
    for k,name in enumerate(['fit','response','parameters']):write(name,sum([r[k] for r in results],[]))
