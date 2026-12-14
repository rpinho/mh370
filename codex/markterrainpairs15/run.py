from profiles import critical, dense, relief, np
from pyproj import Geod,Transformer
from itertools import product
from multiprocessing import Pool
import csv
G=Geod(ellps='WGS84')
P=Transformer.from_crs(4326,3857,always_xy=True)
N=4096
SEED=154938
ALT=[10,20,40,60,80,120]
GRID=list(product([0,-50,50,-150,150,-300,300],[0,-75,75]))
SHIFTS=[(0,0),(0,.5),(0,-.5),(.5,0),(-.5,0)]
def write(path,rows):
    with open(path,'w') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:round(float(v),5) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})

def one(r):
    k=int(r['index'])
    z=np.load('data/grid%02d.npy'%k).astype('f8')
    def rc(pt):
        x,y=P.transform(*pt[:2])
        return np.stack(((float(r['y0'])-y)/150,(x-float(r['x0']))/150),axis=-1)
    a,b=[[float(r[c+t]) for c in ('lon','lat')] for t in ('1','2')]
    az,_,dist=G.inv(*a,*b)
    lon,lat,rev=G.fwd(*a,az,dist/2)
    phi=rev+180
    cross=phi
    along=phi-90
    def at(da,dc):
        return rc(G.fwd(lon,lat,along+np.degrees(np.arctan2(dc,da)),np.hypot(da,dc)))
    mid=rc((lon,lat))
    metres=1/np.abs(np.array([at(100*np.cos(np.deg2rad(along)),100*np.cos(np.deg2rad(cross)))[0]-mid[0],
                                  at(100*np.sin(np.deg2rad(along)),100*np.sin(np.deg2rad(cross)))[1]-mid[1]]))*100
    rng=np.random.default_rng(SEED)
    length=rng.uniform(1000,5000,N)
    bearing=np.r_[along+180*rng.integers(0,2,N),rng.uniform(0,360,N)]
    new=G.fwd(np.full(2*N,lon),np.full(2*N,lat),bearing,np.tile(length,2))
    shifts=np.vstack([np.zeros(2),rc(new)-mid,np.zeros(2)])
    p,q=rc(a)+shifts,rc(b)+shifts
    p[-1],q[-1]=at(-dist/2,0),at(dist/2,0)
    ra,rb=relief(z,p,metres),relief(z,q,metres)
    data=dict(relief_both=np.minimum(ra,rb),relief_either=np.maximum(ra,rb))
    geo=[]
    idx=dict(index=k,i=r['i'],j=r['j'])
    for da,dc in GRID:
        obs=at(da,dc)+shifts
        left=critical(z,p,obs)
        right=critical(z,q,obs)
        geo.append(np.minimum(left,right))
        if (da,dc)==(0,0):
            data.update(midpoint=geo[0],either=np.maximum(left,right))
            result=dict(**idx,sep=dist,heading=along%180,dy=metres[0],dx=metres[1],
                        relief1=ra[0],relief2=rb[0],h1=left[0],h2=right[0])
    geo=np.stack(geo)
    data['best']=np.max(geo,axis=0)
    data['persistent']=np.min(geo[[GRID.index((v,0)) for v in [-150,0,150]]],axis=0)
    ax,bx=GRID[np.argmax(geo[:,0])]
    result.update(best_along=ax,best_cross=bx)
    sensitivity=[]
    for shift,method in product(SHIFTS,[0,1,2]):
        pair=np.stack([p[0],q[0]])+shift
        observer=np.stack([mid,mid])+shift
        val=critical(z,pair,observer) if method==0 else dense(z,pair,observer,method,n=4096)
        check=dense(z,pair,observer,method,n=8192)
        sensitivity.append(dict(**idx,dr=shift[0],dc=shift[1],method=method,h1=val[0],h2=val[1],
                                both=val.min(),diff8192=np.max(abs(check-val))))
    vals=np.array([s['both'] for s in sensitivity])
    result.update(reg_min=vals.min(),reg_max=vals.max(),reg_valid=int(np.isfinite(vals).sum()))
    for alt in ALT:result['reg_above'+str(alt)]=int((vals>alt).sum())
    for name,v in data.items():
        result[name]=v[0]
        result[name+'_rot']=v[-1]
        for label,ctrl in [('line',v[1:1+N]),('random',v[1+N:-1])]:
            valid=ctrl[np.isfinite(ctrl)]
            result[name+'_'+label+'_n']=len(valid)
            result[name+'_'+label+'_median']=np.median(valid)
            result[name+'_'+label+'_tail']=np.mean(valid>=v[0]-1e-7) if np.isfinite(v[0]) else np.nan
    obsrows=[dict(**idx,along=da,cross=dc,both=v[0]) for (da,dc),v in zip(GRID,geo)]
    return result,sensitivity,obsrows,data

def summarize(results):
    rows=[]
    for name in results[0][3]:
        data=np.stack([r[3][name] for r in results])
        keep=np.isfinite(data[:,0])
        data=data[keep]
        thresholds=[] if 'relief' in name else ALT
        for label,part in [('line',data[:,1:1+N]),('random',data[:,1+N:-1])]:
            good=np.isfinite(part).all(axis=0)
            for alt in [None]+thresholds:
                def metric(x):
                    return np.median(x,axis=0) if alt is None else np.sum(x>alt,axis=0)
                val=metric(data[:,0])
                rot=metric(data[:,-1]) if np.isfinite(data[:,-1]).all() else np.nan
                sample=metric(part[:,good])
                lower,median,upper=np.quantile(sample,[.025,.5,.975]) if good.any() else (np.nan,)*3
                rows.append(dict(measure=name,level=alt or 'median',controls=label,n_pairs=len(data),
                                 observed=val,rotated=rot,n_full=int(good.sum()),n_min=np.isfinite(part).sum(axis=1).min(),
                                 ref_low=lower,ref_median=median,ref_high=upper,
                                 tail=np.mean(sample>=val-1e-7) if good.any() else np.nan))
    return rows

if __name__=='__main__':
    with open('data/pairs.csv') as f,Pool(3) as pool:
        results=pool.map(one,csv.DictReader(f))
    write('sites.csv',[r[0] for r in results])
    write('sensitivity.csv',[s for r in results for s in r[1]])
    write('geometry.csv',[s for r in results for s in r[2]])
    write('summary.csv',summarize(results))
