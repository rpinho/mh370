from referee import *
from scipy.interpolate import RegularGridInterpolator
def swap():
    # exploratory co-located March 11-12 sensitivity at midpoint.
    rows=[]
    sx,sy=(),()
    channels=['aqua','viirs']
    px=[];fields={};masks={}
    for sensor in channels:
        x,y,z=product(sensor)
        a,_,ok=layers(z,np.mean(np.diff(x))*90.5,-np.mean(np.diff(y))*111.2,'base')
        fields[sensor]=[RegularGridInterpolator((x,y),a[i].T) for i in (3,4)]
        masks[sensor]=[RegularGridInterpolator((x,y),ok[i].T,method='nearest') for i in (3,4)]
        rec=next(r for r in pre(sensor,'base',7) if r[:2]==(3,4))
        v=rec[2][0];px.append(v[inkm(*v.T,P)<=100])
    s,t=nearest(*px)
    assert len(s)==55
    fs=[model(k)[1] for k in ['H','B']]
    for name,mid in zip(['mid','aqua','viirs'],[(px[0][s]+px[1][t])/2,px[0][s],px[1][t]]):
        for hour in (5,7,9):
            late=96+hour; early=late-24
            x=np.stack([mid]+[back(f,mid,late,early,dtmax=.5) for f in fs])
            m=np.ones(len(mid),bool)
            for sensor in channels:
                m &= masks[sensor][1](mid).astype(bool)
                m &= masks[sensor][0](x).astype(bool).all(0)
            for earlier in channels:
                for later in channels:
                    v=fields[later][1](mid[m]);w=fields[earlier][0](x[:,m])
                    r=stats(np.column_stack([v,w.T]))
                    rows.append(dict(frame=name,hour=hour,source=earlier,dest=later,n=len(v),tiles=len(np.unique(blocks(mid[m],P),axis=0)),**r))
    write('swap',rows)
if __name__=='__main__':swap()
