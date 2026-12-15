from compare import *
N=4096
# random spectral basis, represented as basis rows, grid or sample points as columns
def modes(p,k):
    arg=(p-P)*np.array([90.5,111.2])@k
    return np.concatenate([np.cos(arg),np.sin(arg)],axis=1).T
def centered(A):
    return A-A.mean(-1,keepdims=True)
def wins(Y,X):
    # X each source, Y injected or invalidating target, shapes 3 x samples x pixels, samples x pixels
    e=np.mean((X-Y)**2,-1)
    r=np.mean(Y*X,-1)/(X.std(-1)*Y.std(-1))
    return np.array([np.mean((e.argmin(0)==k)&(r.argmax(0)==k)) for k in range(3)]+[np.mean((e[1]<e[2])&(r[1]>r[2])),np.mean((e[2]<e[1])&(r[2]>r[1]))])
def filtered(features,dims,indices,a,b,s):
    # same masked Gaussian operator as images, 5 - 30 km.
    valid=np.zeros(dims,float)
    valid.ravel()[indices]=1
    use=np.zeros((len(features),valid.size))
    use[:,indices]=features
    use=use.reshape(len(features),*dims)
    def op(k):
        return blur(use,(0,k/b,k/a))/np.maximum(1e-9,blur(valid,(k/b,k/a)))
    out=op(5)-op(30)
    return np.stack([s(field) for field in out])
def test(sensor):
    rng=np.random.default_rng(90799+(sensor=='aqua'))
    x,y,z=product(sensor); grid=np.stack(np.meshgrid(x,y),axis=-1).reshape(-1,2)
    sx=np.mean(np.diff(x))*90.5;sy=-np.mean(np.diff(y))*111.2
    k=rng.normal(size=(2,32))/15
    cache=np.load('../'+sensor+'.npz')
    for j,i,u,C,dat in pre(sensor,'base',7):
        m=inkm(*u[0].T,P)<=100;pos=u[0,m]
        if m.sum()<50 or len(np.unique(blocks(pos,P),axis=0))<5 or i-j>3:continue
        src=np.flatnonzero(np.isfinite(z[j]))
        def L(field):
            return np.stack([sample(field,g[m],x,y) for g in u])
        A=filtered(modes(grid[src],k),z.shape[1:],src,sx,sy,L)
        # cache covers only within 270 km. Valid beyond omitted here; >5.6 30-km sigma.
        dest=cache[f'd7_{i}']
        def T(field):return sample(field,pos,x,y,0)
        B=np.stack([filtered(modes(g,k),z.shape[1:],dest,sx,sy,T) for g in [grid[dest]]+[cache[f'x7_{i}_{j}_{v}'] for v in [0,1]]])
        c=rng.normal(size=(N,len(A))); d=rng.normal(size=c.shape)
        X=centered(c@A.transpose(1,0,2)); growth=centered(d@B[0])
        for idx,kind in enumerate('SHBN'):
            for factor in ([0,.5,1,2] if idx<3 else [1]):
                Y=centered(c@B[idx])+factor*growth if idx<3 else growth
                out=dict(sensor=sensor,start=8+j,end=8+i,n=len(pos),truth=kind,growth=factor,trials=N)
                out.update(dict(zip(['S','H','B','HbeatsB','BbeatsH'],wins(Y,X))))
                yield out
if __name__=='__main__':write('controls',[r for s in ['aqua','viirs'] for r in test(s)])
