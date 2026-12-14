"""Exploratory checks after the frozen terrain run. No tuning on terrain."""
from terrain import *
from itertools import combinations
def interp(a,points,method):
    # Alternative interpolation on the two possible diagonals of a cell.
    i,j=np.floor(points).astype(int).T
    v,w=(points-np.floor(points)).T
    q00=a[i,j];q01=a[i,j+1];q10=a[i+1,j];q11=a[i+1,j+1]
    if method==2:
        w=1-w
        q00,q01,q10,q11=q01,q00,q11,q10
    if method:
        return np.where(v>w,(1-v)*q00+(v-w)*q10+w*q11,(1-w)*q00+(w-v)*q01+v*q11)
    return (1-v)*((1-w)*q00+w*q01)+v*((1-w)*q10+w*q11)
def profile_exact(de,x,y,az,reach):
    k=200
    tx,ty,_=g.fwd(np.full(k+1,x),np.full(k+1,y),np.full(k+1,az),np.linspace(0,reach,k+1))
    px,py=proj.transform(tx,ty)
    t=de.transform
    j=(px-t.c)/t.a-.5
    i=(py-t.f)/t.e-.5
    return np.column_stack((i,j))
def rayset(de,pt,az,reach):
    name,x,y,r=pt
    p=profile_exact(de,x,y,az,reach)
    i,j=np.floor(p.min(axis=0)).astype(int)-3
    z=de.read(1,window=Window(j,i,28,28),masked=True).astype(float).filled(np.nan)
    angles=[]
    for shift in [(0,0),(-.5,0),(.5,0),(0,.5),(0,-.5)]:
        for method in (0,1,2):
            q=interp(z,p-[i,j]+shift,method)
            f=np.arange(1,len(q))/(len(q)-1)
            minimum=np.max((q[1:]-(1-f)*q[0])/f)-q[-1]
            angles.append(max(float(minimum),0))
    assert np.isfinite(angles).all()
    return np.array(angles)
def calc():
    rng=np.random.default_rng(19282)
    y,x=np.indices((32,32))
    z=y*2+x*3-20
    points=rng.uniform(.1,30.9,(4096,2))
    for j in [0,1,2]:assert np.max(abs(interp(z,points,j)-(points@[2,3]-20)))<1e-10
    print('all three interpolation methods checked on 4096 random plane locations')
    checks=[];near=[]
    with rasterio.open(root/'records/grid.tif') as de:
        for point in targets():
            name,x,y,r=point
            # Fit slopes in fixed support, independent of disk radius.
            a,c,steps=sample(de,x,y)
            rng=np.random.default_rng(1774+name)
            th=rng.uniform(0,2*np.pi,4096)
            z=np.c_[np.sin(th),np.cos(th)]*np.sqrt(rng.uniform(2000**2,8000**2,(4096,1)))
            offsets=np.vstack([[0,0],z])
            row={'id':name}
            for radius in [250,500]:
                dy,dx=np.mgrid[-4:5,-4:5]*min(abs(steps))
                keep=np.hypot(dy,dx)<=radius
                relative=np.c_[dy[keep],dx[keep]]
                q=c+(offsets[:,None,:]+relative[None,:,:])/steps
                elev=map_coordinates(a,np.moveaxis(q,-1,0),order=1,prefilter=False,cval=np.nan)
                beta=np.linalg.pinv(np.column_stack((relative,np.ones(len(relative)))))@elev.T
                slope=np.rad2deg(np.arctan(np.linalg.norm(beta[:2],axis=0)))
                row[f'slope{radius}']=round(float(slope[0]),3)
                row[f'tail{radius}']=ratio(slope[1:],slope[0])
            for reach in [500,1000]:
                summ=np.stack([rayset(de,point,k*22.5,reach) for k in range(16)])
                h=summ.max(axis=0)
                b=np.minimum(summ[:8],summ[8:]).max(axis=0)
                for label,val in [('max',h),('opposing',b)]:
                    row[f'{label}{reach}']=round(float(val[0]),2)
                    row[f'{label}{reach}_min']=round(float(val.min()),2)
                    row[f'{label}{reach}_max']=round(float(val.max()),2)
            checks.append(row)
        for p,q in combinations(targets(),2):
            a,b,d=g.inv(*p[1:3],*q[1:3])
            if not 500<=d<=1000:continue
            l=rayset(de,p,a,d/2)
            r=rayset(de,q,b,d/2)
            joint=np.minimum(l,r)
            near.append(dict(first=p[0],second=q[0],separation=round(d,2),first_critical_m=round(l[0],2),second_critical_m=round(r[0],2),both_min=round(joint.min(),2),both_max=round(joint.max(),2),scenarios_both_20=int((joint>20).sum()),scenarios_both_40=int((joint>40).sum())))
    write('stress.csv',checks);write('midpoint.csv',near)
if __name__=='__main__':calc()
