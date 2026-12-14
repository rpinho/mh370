from analysis import *

def independent():
    pts=centers()
    shape={(int(r['id']),r['case']):r for r in csv.DictReader(open('shape.csv'))}
    strikes={int(r['id']):float(r['stripe_bearing'])for r in csv.DictReader(open('texture.csv')) if r['layer']=='0'}
    rng=np.random.default_rng(4407)
    rows=[];scores=[]
    with rasterio.open(files[0]) as d:
        for i,j,dist in paired(pts):
            if dist>=1500:continue
            def cen(n):
                row=shape[n,'base']
                return pts[n]+np.array([float(row['east_m']),float(row['north_m'])])/step(pts[n])
            a,b=cen(i),cen(j)
            az,_,length=geo.inv(*a,*b)
            c=geo.fwd(*a,az,length/2)[:2]
            direction=(strikes[i]+strikes[j])/2
            width=length*(unit(az)@unit(direction+90))
            offset=length*(unit(az)@unit(direction))
            x,y=np.meshgrid(np.array([-width/2,0,width/2]),np.arange(-1500,1500,5))
            east=x*unit(direction+90)[0]+y*unit(direction)[0]
            north=x*unit(direction+90)[1]+y*unit(direction)[1]
            z=geo.fwd(np.full(x.size,c[0]),np.full(x.size,c[1]),np.rad2deg(np.arctan2(east,north)).ravel(),np.hypot(east,north).ravel())
            vals=np.array([val[0]for val in d.sample(zip(z[0],z[1]))]).reshape(x.shape)
            u,v,w=((vals==0)|(vals==256)).T
            # Keep the connected interval containing each measured centroid.
            def interval(col,center):
                k=int(np.rint((center+1500)/5))
                assert col[k]
                idx=np.cumsum(np.r_[1,col[1:]!=col[:-1]])
                return np.flatnonzero(idx==idx[k])
            left,right=interval(u,-offset/2),interval(w,offset/2)
            assert 0<min(left[0],right[0]) and max(left[-1],right[-1])<len(y)-1
            def lengths(lag):
                overlap=np.maximum(0,1+np.minimum(left[-1],right[-1]+lag)-np.maximum(left[0],right[0]+lag))
                return overlap,overlap/(len(left)+len(right)-overlap)
            obs,ratio=lengths(0)
            valid=np.sum(~v[np.intersect1d(left,right)])
            # Uniform relative center lag while keeping cross distance below the pair ceiling.
            span=int(np.floor(np.sqrt(1500**2-width**2)/5))
            lag=rng.integers(-span,span+1,8192)-round(offset/5)
            shifted=lengths(lag)[1]
            scores.append(shifted)
            rows.append([i,j,direction,width,offset,len(left)*5,len(right)*5,obs*5,ratio,valid*5,int((shifted>=ratio).sum())])
    csvout('aligned','a b stripe_az cross_m along_offset_m left_m right_m common_m overlap_ratio observed_mid_m as_large_of8192',rows)
    null=np.mean(scores,axis=0)
    act=np.mean([r[8]for r in rows])
    print('texture-aligned overlap, actual',round(act,5),'random-lag mean at least actual',int((null>=act).sum()),'of 8192','null p95',round(np.percentile(null,95),5))

def template():
    rng=np.random.default_rng(444)
    # Compare mere translations of symmetric and asymmetric shapes.
    Y,X=np.mgrid[-35:36,-35:36]
    values=[]
    for i in range(4096):
        h,w=rng.integers(9,30,size=2)
        # Rectangle with a side-specific edge defect, copied by translation.
        mask=(abs(X)<=w)&(abs(Y)<=h)
        mask &= ~((X>.5*w)&(Y>0)&(Y<.8*h))
        q=Hole(mask)
        values.append([dice(q,q,mirror(unit(90))),dice(q,q,np.eye(2))])
    print('4096 translated asymmetric templates, median mirror and translation Dice',np.median(values,axis=0).round(4))
if __name__=='__main__':
    template()
    independent()
