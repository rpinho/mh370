from timing import *
# Post-screen diagnostic. Use guaranteed point at the small-distance end.
x,y,_=blocks(spans('witness'),1)
i=np.argmin(delay(x,y,0,sat[0,0]));x,y=x[i],y[i]
refs=np.r_[0,np.loadtxt(ROOT/'clock.csv',delimiter=',',skiprows=1)[:,1]]
os.chdir(ROOT)
print('witness',x,y)
for k,p in masks.data():
    time,angle=np.meshgrid(refs[k]+np.arange(-60,61),np.arange(360.))
    pt=time.ravel()[:,None]+np.array([0,8.027])
    a=np.radians(angle.ravel())[:,None]
    f,v,s,e=masks.curve(p,'s2')
    assert np.min(pt)>s and np.max(pt)<e
    def rotate(q):
        u,w,h=np.moveaxis(q,-1,0)
        return np.stack([u*np.cos(a)-w*np.sin(a),u*np.sin(a)+w*np.cos(a),h],-1)
    q=rotate(f(pt)-[p[-1,0],p[-1,1],0]);vel=rotate(v(pt))
    u,w,z=np.moveaxis(q,-1,0)
    d=np.hypot(u,w)
    xx,yy,_=G.fwd(np.full_like(d,x),np.full_like(d,y),np.rad2deg(np.arctan2(u,w)),d)
    bto=np.array([delay(xx,yy,z,S) for S in sat])
    res=abs(masks.margins(bto)).max(axis=(0,2,3))
    if res.min()>1:continue
    j=res.argmin()
    print('case',k,'timing-only fits in grid',(res<=1).sum(),'time',time.ravel()[j],'rotation',angle.ravel()[j])
    print('distances from terminal and heights m',d[j],z[j],'BTO us',bto[:,j],'worst normalized residual',res[j])
    for ep in ('hermite','linear'):
        hz=[]
        for b in range(2):
            _,offset,coeff=masks.terms(xx[j,b],yy[j,b],z[j,b],b,ep)
            hz.append(offset+np.dot(coeff,vel[j,b]))
        print(ep,'BFO before startup or noise, Hz',np.array(hz),'difference',float(hz[0]-hz[1]))
        assert hz[0]-hz[1]<132
