from resolve import *

def split(H,keep):
    t,q,v,h,r,s,d=[el[keep] for el in H]
    def half(x):
        a,b,c,d=np.moveaxis(x,2,0)
        z=(a+3*b+3*c+d)/8
        return np.concatenate([np.stack([a,(a+b)/2,(a+2*b+c)/4,z],2),np.stack([z,(b+2*c+d)/4,(c+d)/2,d],2)])
    y=t.mean(1)
    tt=np.vstack([np.c_[t[:,0],y],np.c_[y,t[:,1]]])
    return tt,half(q),half(v),*[np.tile(el,2)for el in (h,r,s,d)]
def assess(ep,id,k,m,clock):
    H=hulls(k,m,clock,2000)
    initial=diff(ep,k,m,1,H,pts[id])>=132-1e-7
    if not initial.any():return 0,np.inf
    H=tuple(el[initial]for el in H)
    for step in [10,5,2,1,.5,.25,.125]:
        result=[]
        for i in range(0,len(H[0]),100):
            S=tuple(el[i:i+100]for el in H)
            result.append(localcheck(ep,id,2000,m,S,1,step,case=k,filteronly=True))
        keep=np.concatenate(result)
        if not keep.any():return 0,np.inf
        H=split(H,keep)
    return keep.sum(),np.maximum(H[0][:,0]-ref[k],ref[k]-H[0][:,1]).min()
def run():
    rows=[];fails=[]
    for ep in ephem:
        for id in pts:
            count=0;earliest=np.inf
            for k in range(1,11):
                for m in methods:
                    n,d=assess(ep,id,k,m,163.901)
                    if n:fails.append([ep,id,k,m,n,d])
                    count+=n;earliest=min(earliest,d)
            rows.append([ep,id,count,earliest])
    save('earliest','ep id unresolved_subcells min_offset_s',rows)
    assert not fails
    print('earliest clock unresolved',fails)
if __name__=='__main__':run()
