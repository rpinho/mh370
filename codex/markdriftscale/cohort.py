from shared import *
def selection(x,y):
    nodes=np.linspace(0.,along[-1],int(np.ceil(along[-1]*4))+1)
    tree=cKDTree(chord(*line(nodes)[:2]))
    idx=np.where((y>=-40)&(y<=-24)&(x>=85)&(x<103))[0]
    d,z=tree.query(chord(x[idx],y[idx]),distance_upper_bound=62.7)
    rows=idx[d<62.7];s=nodes[z[d<62.7]]
    d=geo.inv(x[rows],y[rows],*line(s)[:2])[2]/1000.
    # Refine around each near-threshold point. True foot on piecewise geodesic can lie at a vertex.
    for j in np.where(abs(d-62.5)<.25)[0]:
        i=rows[j]
        def gap(t):return geo.inv(x[i],y[i],*line(t)[:2])[2]/1000.
        candidates=[(d[j],s[j])]
        for l,h in zip(along[:-1],along[1:]):
            lo=max(l,s[j]-15);hi=min(h,s[j]+15)
            if hi<=lo:continue
            res=minimize_scalar(gap,bounds=(lo,hi),method='bounded')
            candidates.extend([(res.fun,res.x),(gap(lo),lo),(gap(hi),hi)])
        d[j],s[j]=min(candidates)
    take=d<=62.5
    return rows[take],s[take],d[take]
def choose():
    q=np.load(data)
    id,t,x,y,u=(q[k] for k in ['drifter_id','time_sec','lon','lat','undrogued'])
    assert np.all((id[1:]>id[:-1])|((id[1:]==id[:-1])&(t[1:]>t[:-1])))
    tx=t.astype('datetime64[s]');yr=tx.astype('datetime64[Y]').astype(int)+1970
    print(len(t),len(np.unique(id)),'from',tx.min(),'to',tx.max())
    a,s,d=selection(x.astype(float),y.astype(float))
    _,j=np.unique(id[a],return_index=True)
    a,s,d=a[j],s[j],d[j]
    ends=np.searchsorted(id,id[a],side='right')
    # Refine foot and tangent by global per-segment geodesic minimization for every selected ID.
    for j,i in enumerate(a):
        def gap(t):return geo.inv(float(x[i]),float(y[i]),*line(t)[:2])[2]/1000.
        candidates=[(gap(t),t) for t in along]
        for l,h in zip(along[:-1],along[1:]):
            if min(gap(l),gap(h))>d[j]+h-l: continue
            res=minimize_scalar(gap,bounds=(l,h),method='bounded')
            candidates.append((res.fun,res.x))
        D,S=min(candidates)
        assert abs(D-d[j])<=.13 and D<=62.5
        s[j],d[j]=S,D
    azimuth=line(s)[2]
    z=trial(x[a].astype(float),y[a].astype(float),azimuth)
    out=np.full((len(a),5),-1,dtype=int)
    stable=np.zeros_like(out,dtype=bool)
    for i,(k,e) in enumerate(zip(a,ends)):
        for h,day in enumerate([30,90,180,360,510]):
            when=t[k]+day*86400
            l=k+np.searchsorted(t[k:e],when)
            if l<e and t[l]==when:
                out[i,h]=l
                stable[i,h]=np.all(u[k:l+1]==u[k])
    write('cohort','id day year und lon lat km_arc km_offset az available_days',
          [[id[k],tx[k],yr[k],int(u[k]),float(x[k]),float(y[k]),s[j],d[j],azimuth[j],
            ' '.join(str(day) for day,h in zip([30,90,180,360,510],out[j]) if h>=0)]
           for j,k in enumerate(a)])
    print('eligible',len(a),'und',u[a].sum(),'tail',np.sum(s==along[-1]),'head',np.sum(s==0))
    print('year counts',np.unique(yr[a],return_counts=True))
    for v in [True,False]:
        use=u[a]==v
        print('und',v,'n',use.sum(),'followups',(out[use]>=0).sum(axis=0),'stable',stable[use].sum(axis=0))
    print('March event within 45 days',[(tx[k],u[k]) for k in a if abs(t[k]-1394236800)<=45*86400])
    np.savez('tmp/cohort.npz',a=a,out=out,stable=stable,z=z,year=yr[a])
if __name__=='__main__':choose()
