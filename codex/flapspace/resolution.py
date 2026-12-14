from compare import *
def bins(a,lat,lon):
    return np.lib.stride_tricks.sliding_window_view(a,(lat,lon),axis=(1,2)).sum(axis=(-1,-2))
def main():
    v=np.stack([calc(y,d) for y,d in tasks()]).reshape(22,10,24,45,24)
    den=np.sum(np.isfinite(v),axis=(2,4))
    num=np.nansum(v,axis=(2,4))
    for h,w in [(1,1),(2,5)]:
        n=bins(den,h,w)
        m=bins(num,h,w)/n
        l,z,top,usable=metric(m,n,.5*h*w/10)
        data=[]
        for i,j in np.ndindex(n.shape[1:]):
            if np.isfinite(l[Y,i,j]):
                data.append(dict(west=69+j,north_degS=33+i,count=n[Y,i,j],mean=m[Y,i,j],N=len(valid(usable[:,i,j])),pct=pct(l[Y,i,j]),rank=rank(l[Y],l[Y,i,j]),temporal_rank=rank(usable[:,i,j],m[Y,i,j])))
        data.sort(key=lambda r:r['rank'])
        write(f'scan{w}',data)
if __name__=='__main__':
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning);main()
