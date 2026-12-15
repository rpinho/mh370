from measure import *
from scipy.spatial import cKDTree
def gradient(eleve,t,pts,width):
    x,y=pts.T
    h=np.full(len(x),width)
    vals=[]
    for b in (90,270,0,180):
        a,c=G.fwd(x,y,np.full(len(x),float(b)),h)[:2]
        vals.append(eleve(np.column_stack((t,c,a))))
    u,v=(vals[3]-vals[2])/(2*width),(vals[0]-vals[1])/(2*width)
    f=2*7.2921159e-5*np.sin(np.deg2rad(y))
    return 9.81*np.column_stack([u/f,v/f])
def motion():
    t=np.linspace(1/3,364,1457);sec=t*3600
    H,U=model('H');B,V=model('B');w=winds()
    pathH=track(U,w);pathB=track(V,w)
    p,q=pathH(t).T,pathB(t).T
    pts=np.stack([p,q])
    bearing,_,d=G.inv(*p[-1],*q[-1]);axis=-np.array([np.sin(np.deg2rad(bearing)),np.cos(np.deg2rad(bearing))])
    def along(p,f):return f(np.column_stack([t,p[:,1],p[:,0]]))
    def project(z):return np.trapezoid(z@axis,sec)/1000
    result=[]
    for which,ph,pb in [('actual',p,q),('fixedH',p,p),('fixedB',q,q),('site',np.tile(P,(len(t),1)),np.tile(P,(len(t),1)))]:
        total=along(ph,U)-along(pb,V)
        wind=.012*(along(ph,w)-along(pb,w))
        for scale in [5000,15000,30000,50000,100000]:
            geo=gradient(H,t,ph,scale)-gradient(B,t,pb,scale)
            result.append(dict(path=which,radius=scale/1000,along=project(total),geostrophic=project(geo),unexplained=project(total-geo),wind=project(wind),raw=d/1000,rmse=np.sqrt(np.mean(np.sum((total-geo)**2,axis=1)))))
    assert abs(project(along(p,U)-along(q,V)+.012*(along(p,w)-along(q,w)))-d/1000)<1.5
    write('breakdown',result)
    hist=[]
    for i in np.arange(0,len(t),96):
        hist.append(dict(hours=t[i],lonH=p[i,0],latH=p[i,1],lonB=q[i,0],latB=q[i,1],gap=G.inv(*p[i],*q[i])[2]/1000))
    write('timing',hist)
def match(z,where,r):
    t,x,y,h,adt,geoid,F,level,current=z
    p=where[r['where']];lonlat=p(t).T if callable(p) else p
    d=inkm(x,y,lonlat)
    j=d.argmin();sep=d[j]
    s=inkm(x,y,[x[j],y[j]])*np.sign(t-t[j])
    m=(abs(s)<=r['radius'])&(d<=200)
    s=s[m];dh=level[m]
    da=np.diff(s);mu=s.mean()
    weights=-da*np.cumsum(s-mu)[:-1]/np.sum((s-mu)**2)
    assert abs(weights.sum()-1)<1e-10 and np.min(weights)>=0
    slope=np.diff(dh,axis=0)/da[:,None]
    fac=9.81/(2*7.2921159e-5*np.sin(np.deg2rad(y[m].mean())))/1000
    assert np.max(abs((weights@slope)*fac-[r['vH'],r['vB']]))<1e-8
    az=G.inv(x[m][:-1],y[m][:-1],x[m][1:],y[m][1:])[0]
    norm=np.stack([-np.cos(np.deg2rad(az)),np.sin(np.deg2rad(az))],axis=-1)
    v=(current[m][1:]+current[m][:-1])/2
    uv=weights@np.sum(v*norm[:,None,:],axis=-1)
    return dict(r,cH=uv[0],cB=uv[1])
def analyze(rows):
    agg=[]
    for wh in ['FD','H','B']:
        for radius in [50,100,150]:
            for count in [200,100,50]:
                for maxgap in [1000,30]:
                    rs=[r for r in rows if r['where']==wh and r['radius']==radius and r['sep']<=count and r['maxgap']<=maxgap]
                    if len(rs)<1:continue
                    a={k:np.array([r[k] for r in rs]) for k in rs[0]}
                    out=dict(where=wh,radius=radius,within=count,gap=maxgap,n=len(rs))
                    for tag,p,q in [('rms','rmsH','rmsB'),('raw','rawH','rawB'),('alt','altH','altB'),('geo','vH','vB'),('robust','vRH','vRB'),('measured','cH','cB')]:
                        h,b=a[p],a[q]
                        if tag in ('geo','robust','measured'):
                            o=a['vRO' if tag=='robust' else 'vO']
                            h,b=abs(h-o),abs(b-o)
                        out[tag+'H']=np.mean(h);out[tag+'B']=np.mean(b);out[tag+'winsB']=int(np.sum(b<h))
                    out.update(sameWinner=int(np.sum((abs(a['vH']-a['vO'])<abs(a['vB']-a['vO']))==(abs(a['cH']-a['vO'])<abs(a['cB']-a['vO'])))),misH=np.mean(abs(a['vH']-a['cH'])),misB=np.mean(abs(a['vB']-a['cB'])),gapGeo=np.mean(abs(a['vH']-a['vB'])))
                    agg.append(out)
    write('score',agg)
def repeated(allz):
    passes={k[6]:k for k in allz}
    results=[]
    for k in passes:
        if not k.startswith('j2') or k[-3:]!='209' or k[:-3]+'210' not in passes:continue
        old,new=passes[k],passes[k[:-3]+'210']
        # Pair nearest repeat points, require mutual nearest and 4km
        x,y=old[1:3];u,v=new[1:3]
        a,b=np.meshgrid(np.arange(len(x)),np.arange(len(u)),indexing='ij')
        d=G.inv(x[a],y[a],u[b],v[b])[2]/1000
        p=np.arange(len(x));q=d.argmin(axis=1)
        mask=(d.argmin(axis=0)[q]==p)&(d[p,q]<4)&(inkm(x,y,P)<=200)&(inkm(u,v,P)[q]<=200)
        if mask.sum()<8:continue
        p=p[mask];q=q[mask]
        dh=new[3][q]-old[3][p]
        dm=new[7][q]-old[7][p]
        err=dm-dh[:,None]
        s=summary(err)
        results.append(dict(Pass=k[:7],n=len(p),distance=np.mean(d[p,q]),obsmean=np.mean(dh),Hmean=dm[:,0].mean(),Bmean=dm[:,1].mean(),centredH=s[0],centredB=s[1],rawH=np.sqrt(np.mean(err[:,0]**2)),rawB=np.sqrt(np.mean(err[:,1]**2))))
    write('repeat',results)
def main():
    motion()
    rows=[];allz=[]
    for z,where in data():
        allz.append(z)
        for wh in where:
            rows.extend(match(z,where,r) for r in assess(z,wh,where,[50,100,150]))
    analyze(rows);write('profiles',rows);repeated(allz)
if __name__=='__main__':main()
