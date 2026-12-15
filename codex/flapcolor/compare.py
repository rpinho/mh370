from paths import *
from scipy.ndimage import gaussian_filter as blur,map_coordinates as gather, binary_erosion
def smooth(a,sigma):
    m=np.isfinite(a);w=blur(m.astype(float),sigma)
    return blur(np.nan_to_num(a),sigma)/np.maximum(w,1e-9),w
def layers(a,sx,sy,name):
    w={'narrow':2,'loose':5,'strict':5,'raw':0,'wide':9}.get(name,5)
    b={'small':15,'big':60}.get(name,30)
    sp=lambda k:(0,k/sy,k/sx)
    detail,density=smooth(a,sp(w))
    mean,_=smooth(a,sp(b))
    valid=np.isfinite(a)&(density>=.35)
    if name=='loose': valid=density>=.25
    if name=='strict':
        valid=np.stack([binary_erosion(np.isfinite(k)) for k in a])&(density>=.7)
    if name=='raw':valid=np.isfinite(a)
    return detail-mean,detail,valid
def sample(field,xy,x,y,how=1):
    return gather(field,[(xy[:,1]-y[0])/(y[-1]-y[0])*(len(y)-1),(xy[:,0]-x[0])/(x[-1]-x[0])*(len(x)-1)],order=how,mode='nearest')
def blocks(z,p):
    return np.floor((z-P)*[90.5,111.2]/20).astype(int)
def pre(sensor,opt,hour):
    x,y,data=product(sensor)
    xx,yy=np.meshgrid(x,y)
    image=np.column_stack((xx.ravel(),yy.ravel()))
    sx=np.mean(np.diff(x))*90.5;sy=-np.mean(np.diff(y))*111.2
    a,raw,ok=layers(data,sx,sy,opt)
    cache=np.load('../'+sensor+'.npz')
    for i in range(1,7):
        idx=cache[f'd{hour}_{i}']
        v=image[idx];centers=cache[f'p{hour}_{i}']
        for j in range(i):
            if i-j>3 and not (i==6 and j==0): continue
            u=[v]+[cache[f'x{hour}_{i}_{j}_{k}'] for k in [0,1]]
            mask=ok[i].ravel()[idx]
            for g in u:mask=mask&sample(ok[j],g,x,y,0)
            matched=np.flatnonzero(mask)
            u=np.array([g[matched] for g in u])
            dat=[]
            for field in [a,raw]:
                source=np.stack([sample(field[j],g,x,y,0 if opt=='raw' else 1) for g in u])
                obs=field[i].ravel()[idx][matched]
                dat.append(np.column_stack([obs,source.T]))
            yield j,i,u,centers,dat
def score(A):
    v=A-A.mean(0)
    rms=np.sqrt(np.mean((v[:,1:]-v[:,:1])**2,axis=0))
    r=np.mean(v[:,1:]*v[:,:1],axis=0)/(np.std(v[:,:1])*np.std(v[:,1:],axis=0))
    return rms,r
def rows(sensor,opt,hour):
    for j,i,u,C,dat in pre(sensor,opt,hour):
        for name,p in zip(['FD','H','B'],C):
            d=inkm(*u[0].T,p)
            for radius in ([50,100,200] if name=='FD' else [100]):
                m=d<=radius
                n=int(m.sum())
                xy=u[0,m]
                ng=len(np.unique(blocks(xy,p),axis=0))
                qualifies=int(n>=50 and ng>=5)
                pair=dict(sensor=sensor,opt=opt,hour=hour,start=j+8,end=i+8,where=name,radius=radius,n=n,tiles=ng,ok=qualifies)
                diff=inkm(*u[1,m].T,u[2,m]) if n else [np.nan]
                pair['sep']=np.median(diff)
                for A,key in zip(dat,['detail','log']):
                    vals=score(A[m]) if n>=5 else [np.full(3,np.nan)]*2
                    for title,group in zip(['error','r'],vals):
                        for label,val in zip('SHB',group):pair[f'{key}_{title}_{label}']=val
                yield pair
def write(f,out):
    with open(f+'.csv','w')as fp:
        w=csv.DictWriter(fp,fieldnames=out[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in out:w.writerow({k:(round(float(a),6) if isinstance(a,(float,np.floating)) else a) for k,a in r.items()})
def overview(out):
    agg=[]
    keys=['sensor','opt','hour','where','radius']
    for k in sorted({tuple(r[n]for n in keys) for r in out}):
        g=[r for r in out if r['ok'] and tuple(r[n] for n in keys)==k and r['end']-r['start']<=3]
        details=dict(zip(keys,k))
        details['passed']=len(g)
        for name in ['detail','log']:
            er=np.array([[r[f'{name}_error_{s}'] for s in 'SHB'] for r in g]).reshape(-1,3)
            cr=np.array([[r[f'{name}_r_{s}'] for s in 'SHB']for r in g]).reshape(-1,3)
            for i,tag in enumerate('SHB'):
                details[name+'wins'+tag]=int(np.sum((er.argmin(1)==i)&(cr.argmax(1)==i)))
                details[name+'error'+tag]=np.mean(er[:,i]) if len(g) else np.nan
                details[name+'r'+tag]=np.mean(cr[:,i]) if len(g) else np.nan
        agg.append(details)
    return agg
def main():
    out=[r for sensor in ['aqua','viirs'] for opt in ['base','loose','strict','wide','narrow','raw','small','big'] for hour in ([5,7,9] if opt=='base' else [7]) for r in rows(sensor,opt,hour)]
    write('pairs',out);write('summary',overview(out))
    for r in out:
        if r['opt']=='base' and r['hour']==7 and r['where']=='FD' and r['radius']==100 and r['ok']:
            print(r['sensor'],r['start'],r['end'],r['n'],r['tiles'],*[round(r[k],3) for k in ['sep','detail_error_S','detail_error_H','detail_error_B','detail_r_S','detail_r_H','detail_r_B']])
if __name__=='__main__':main()
