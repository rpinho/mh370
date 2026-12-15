from fields import *
def product(k):
    from scipy.io import netcdf_file
    with netcdf_file('../raw/'+k+'.nc',mmap=False)as f:
        v=f.variables
        t=np.array(v['time'].data,dtype='datetime64[s]')
        assert np.all(t==np.datetime64('2014-03-08T12:00:00')+np.arange(7)*np.timedelta64(1,'D'))
        x,y=[v[q].data.astype(float) for q in ['longitude','latitude']]
        a=np.squeeze(v['chlor_a'].data).astype(float)
        assert a.shape==(7,len(y),len(x)) and (np.nanmin(a)>0) and np.nanmax(a)<100
        assert np.all(np.diff(y)<0) and np.all(np.diff(x)>0)
        return x,y,np.log(a)
def back(f,z,t0,t1,dtmax=3):
    n=int(np.ceil(abs(t0-t1)/dtmax));h=(t1-t0)/n
    def move(p,t):
        x,y=p.T
        u,v=f(np.column_stack([np.full(len(x),t),y,x])).T
        c=np.deg2rad(y);e=.00669437999014;d=1-e*np.sin(c)**2
        return np.rad2deg(3600*h*np.column_stack([u*np.sqrt(d)/np.cos(c),v*d**1.5/(1-e)])/6378137)
    for i in range(n):
        t=t0+h*i
        a=move(z,t);b=move(z+.5*a,t+.5*h)
        cp=move(z+.5*b,t+.5*h);d=move(z+cp,t+h)
        z=z+(a+2*b+2*cp+d)/6
    return z
def build():
    _,H=model('H');_,B=model('B')
    funcs=[H,B];tracks=[track(f,winds()) for f in funcs]
    for sensor in ['aqua','viirs']:
        x,y,z=product(sensor)
        xx,yy=np.meshgrid(x,y)
        p=np.column_stack((xx.ravel(),yy.ravel()))
        near=inkm(*p.T,P).reshape(xx.shape)<=270
        out={}
        for utc in (7,5,9):
            for i in range(1,7):
                hour=i*24+utc
                idx=np.flatnonzero(np.isfinite(z[i])&near)
                dest=p[idx]
                out[f'd{utc}_{i}']=idx
                out[f'p{utc}_{i}']=np.array([P]+[f(hour) for f in tracks])
                for j,f in enumerate(funcs):
                    u=dest
                    for t in range(i-1,-1,-1):
                        if i-t>3 and i!=6:break
                        u=back(f,u,t*24+24+utc,t*24+utc)
                        out[f'x{utc}_{i}_{t}_{j}']=u
                        if t==i-1 and utc==7:
                            fine=back(f,dest,hour,hour-24,dtmax=1)
                            assert np.max(inkm(*fine.T,u))<.1
        print(sensor,'matched samples',sum(len(out[f'd7_{i}']) for i in range(1,7)))
        np.savez('../'+sensor+'.npz',**out)
if __name__=='__main__':build()
