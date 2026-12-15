import numpy as np
def channel(z,v,delta):
    # Each ramp around the minimum ends at the first upward crossing of turning speed.
    i=int(np.argmin(v))
    if not (np.all(np.isfinite(v)) and np.all(np.diff(z)>0) and 0<i<len(z)-1):return None
    m=v[i]; turn=m+delta
    if not delta:return (m,z[i],z[i],0.)
    pieces=[]; ends=[]
    for d in (-1,1):
        j=i
        while 0<=j+d<len(z):
            a,b=v[j],v[j+d]; x=z[j]; y=z[j+d]
            if b>=turn:
                y=x+(y-x)*(turn-a)/(b-a); b=turn
            pieces.append((a,b,abs(y-x)))
            if b>=turn:ends.append(y);break
            j+=d
        else:return None
    a,b,h=np.asarray(pieces).T
    u=np.sqrt((turn-a)*(turn+a))/turn
    w=np.sqrt((turn-b)*(turn+b))/turn
    # Exact range and time integrals in a linear sound-speed layer.
    horizontal=h*(a+b)/(turn*(u+w))
    r=(u-w)/(1-u*w)
    factor=np.ones_like(r)
    np.divide(np.arctanh(r),r,out=factor,where=r!=0)
    time=horizontal*factor/(turn*(1-u*w))
    return (horizontal.sum()/time.sum(),*ends,2*horizontal.sum())
