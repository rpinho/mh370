from compare import *
from scipy.spatial import cKDTree
from scipy.stats import pearsonr
from scipy.integrate import solve_ivp
def verify(sensor):
    x,y,a=product(sensor)
    grid=np.stack(np.meshgrid(x,y),axis=-1).reshape(-1,2)
    dist=inkm(*grid.T,P)
    sizes=[]
    for radius in [50,100,200]:
        p=np.isfinite(a.reshape((7,-1))[:,dist<=radius])
        counts=dict(zip(('d'+str(d) for d in range(8,15)),p.sum(1)))
        sizes.append(dict(sensor=sensor,radius=radius,total=p.shape[1],**counts,common814=np.sum(p[0]&p[6])))
        if radius==50:assert not np.any(p[5:])
    # nearest-neighbor raw regression, all predictions are exact source values
    for j,i,u,C,dat in pre(sensor,'raw',7):
        assert np.isin(dat[1][:,1:],a[j]).all()
    return sizes
def stats(A):
    v=A[:,0]
    result={}
    for tag,w in zip('SHB',A[:,1:].T):
        result[tag+'RMS']=np.std(v-w)
        result[tag+'R']=pearsonr(v,w).statistic
    return result
def nearest(v,w):
    if not len(v) or not len(w):return np.empty(0,int),np.empty(0,int)
    # mutual nearest after complete masking, 2.6 km maximum
    scale=np.array([90.5,111.2])
    k,m=cKDTree(w*scale).query(v*scale)
    _,back=cKDTree(v*scale).query(w*scale)
    idx=np.flatnonzero((back[m]==np.arange(len(v)))&(k<=2.6))
    return idx,m[idx]
def execute():
    assert len(nearest(P[None],np.empty((0,2)))[0])==0
    support=[];allrows=[];joint=[];days=[]
    masks={}
    for sensor in ['aqua','viirs']:
        support+=verify(sensor)
        x,y,z=product(sensor)
        f,_,valid=layers(z,np.mean(np.diff(x))*90.5,-np.mean(np.diff(y))*111.2,'base')
        grid=np.stack(np.meshgrid(x,y),axis=-1).reshape(-1,2)
        m0=inkm(*grid.T,P)<=100
        for i in range(7):
            m=m0&valid[i].ravel()
            masks[sensor,i]=(grid[m],f[i].ravel()[m])
    write('available',support)
    for i in range(7):
        v,a=masks['aqua',i];w,b=masks['viirs',i]
        s,t=nearest(v,w)
        days.append(dict(day=8+i,count=len(s),tiles=len(np.unique(blocks(v[s],P),axis=0)),spread=np.std(a[s]-b[t]) if len(s)>4 else np.nan,r=pearsonr(a[s],b[t]).statistic if len(s)>4 else np.nan))
    write('sameday',days)
    for A,B in zip(pre('aqua','base',7),pre('viirs','base',7)):
        assert A[:2]==B[:2]
        j,i=A[:2]
        pair=[]
        for record,sensor in zip([A,B],['aqua','viirs']):
            u=record[2];m=inkm(*u[0].T,P)<=100
            x=u[0,m];z=record[4][0][m];pair.append((x,z))
            if len(x)<50: continue
            tiles,code=np.unique(blocks(x,P),axis=0,return_inverse=True)
            if len(tiles)<5: continue
            r=stats(z)
            score0,score1=score(z)
            np.testing.assert_allclose(score0,[r[k+'RMS'] for k in 'SHB'],atol=1e-9)
            np.testing.assert_allclose(score1,[r[k+'R'] for k in 'SHB'],atol=1e-9)
            winners=[]
            for drop in range(len(tiles)):
                err,corr=score(z[code!=drop])
                winners.append('SHB'[err.argmin()] if err.argmin()==corr.argmax() else '-')
            allrows.append(dict(sensor=sensor,start=j+8,end=i+8,n=len(z),spread=np.std(z[:,2]-z[:,3]),tiles=len(tiles),stable=''.join(winners),**r))
        (x,z),(x2,z2)=pair;s,t=nearest(x,x2)
        for sensor,arr in [('aqua',z[s]),('viirs',z2[t])]:
            joint.append(dict(sensor=sensor,start=8+j,end=8+i,n=len(s),tiles=len(np.unique(blocks(x[s],P),axis=0)),**(stats(arr) if len(arr)>=5 else dict.fromkeys(['SRMS','SR','HRMS','HR','BRMS','BR'],np.nan))))
    write('jackknife',allrows);write('colocated',joint)
if __name__=='__main__':execute()
