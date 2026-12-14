from grid import *
rng=np.random.default_rng(661022)
for n in range(4096):
    h,w=rng.integers(6,21,2)
    x,y=rng.uniform(-3,3,2)
    a,b=rng.uniform(.2,1.1,2)
    xs=overlap(0,1,9,x,a)
    ys=overlap(0,1,8,y,b)
    m=rng.choice([0,1,3,256],(h,w)).astype('u2')
    if n%4==0:m[:]=rng.choice([0,1,256])
    f=np.zeros((8,9),'u1')
    for i in range(0,h,9):
        for j in range(0,w,8):
            tile=np.ascontiguousarray(m[i:i+9,j:j+8])
            mark(tile,tile.shape,(i,j),ys,xs,f,int(tile.min()) if tile.min()==tile.max() else -1)
    ax=np.arange(9)[:,None]-x-np.arange(w)*a
    ay=np.arange(8)[:,None]-y-np.arange(h)*b
    xl=(ax<a)&(ax>-1)
    yl=(ay<b)&(ay>-1)
    ref=(yl@((m!=0)&(m!=256))@xl.T).astype('u1')+2*(yl@(m==256)@xl.T)+4*(yl@(m==0)@xl.T)
    assert np.array_equal(ref,f)
    out=np.zeros_like(f)
    combine(out,f,ys,xs,h,w,True)
    full=(np.arange(9)>=x)&(np.arange(9)+1<=x+w*a)
    full=full[None,:]&((np.arange(8)>=y)&(np.arange(8)+1<=y+h*b))[:,None]
    assert np.array_equal((out&2)>0,full&~(yl@((m==0)|(m==256))@xl.T))
    assert np.array_equal((out&8)>0,full&~(yl@(m==256)@xl.T))
    # Interior five-square, then a channel to the edge.
    b0=np.zeros((18,18),bool)
    p,q=rng.integers(3,10,2)
    b0[p:p+5,q:q+5]=True
    b0[0,:]=1
    assert witnesses(b0).max()==3
    for cut in (False,True):
        if cut:b0[:p,q]=True
        lab,_=ndi.label(b0,np.ones((3,3)))
        assert (lab[p,q] in exterior(lab))==cut
print('4096 tiled overlaps and coverage, 4096 interior witnesses and 4096 exterior escapes verified')
