import numpy as np
def fewest(values,need):
    """Equal-cost discrete units, strict flip. Return witness and predecessor."""
    vec=values.ravel()
    order=np.argsort(-vec,kind='stable')
    order=order[vec[order]>0]
    sums=np.cumsum(vec[order])
    k=np.searchsorted(sums,need,side='right')
    if k==len(order):return None
    return order[:k+1],sums[k],sums[k-1] if k else 0.
def integral(matrix):
    return np.pad(matrix.cumsum(0).cumsum(1),((1,0),(1,0)))
def windows(prefix,k):
    return prefix[k:,k:]-prefix[:-k,k:]-prefix[k:,:-k]+prefix[:-k,:-k]
def square(gains,need):
    """Search every smaller side, including nonmonotone signed fields."""
    best=0.
    pf=integral(gains)
    for k in range(1,min(gains.shape)+1):
        field=windows(pf,k)
        idx=np.unravel_index(field.argmax(),field.shape)
        peak=field[idx]
        if peak>need:
            return (int(idx[0]),int(idx[1]),k),float(peak),float(best)
        best=max(best,peak)
    return None
