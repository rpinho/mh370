from source import *
from scipy.stats import theilslopes
from scipy.interpolate import RegularGridInterpolator
def write(path,rows):
    with open(path+'.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:w.writerow({k:(round(float(a),6) if isinstance(a,(float,np.floating)) else a) for k,a in r.items()})
def slopes(along,heights):
    scale=100*((along-along.mean())@heights)/np.sum((along-along.mean())**2)
    return scale
def summary(v):
    return np.sqrt(np.mean((v-v.mean(axis=0))**2,axis=0))
def assess(z,wh,where,radii):
    t,x,y,h,adt,geoid,F,level,current=z
    p=where[wh]
    lonlat=p(t).T if callable(p) else p
    d=inkm(x,y,lonlat)
    j=d.argmin();sep=d[j]
    if sep>200:return
    distance=inkm(x,y,[x[j],y[j]])*np.sign(t-t[j])
    for radius in radii:
        m=(abs(distance)<=radius)&(d<=200)
        if m.sum()<8 or np.min(distance[m])>-.5*radius or np.max(distance[m])<.5*radius:continue
        a=distance[m]
        dtot=np.ptp(a)
        azimuth=G.inv(x[m][0],y[m][0],x[m][-1],y[m][-1])[0]
        cross=np.array([-np.cos(np.deg2rad(azimuth)),np.sin(np.deg2rad(azimuth))])
        yref=y[m].mean()
        fac=9.81/(2*7.2921159e-5*np.sin(np.deg2rad(yref)))/100000
        fields=np.column_stack([h[m]+adt[m],level[m],h[m],h[m]+geoid[m]])
        if not np.isfinite(fields).all():
            print('outside MDT',F,wh,radius)
            continue
        obs,hy,br,anom,alt=slopes(a,fields)
        slopes2=np.array([theilslopes(v,a).slope*100 for v in fields.T])
        rms=summary(fields[:,1:3]-fields[:,:1])
        raw=summary(fields[:,1:3]-fields[:,3:4])
        mss=summary(fields[:,1:3]-fields[:,4:5])
        direct=current[m].mean(0)@cross
        yield dict(track=F,where=wh,radius=radius,t=t[j],x=x[j],y=y[j],sep=sep,n=int(m.sum()),span=dtot,maxgap=np.max(np.diff(a)),rmsH=rms[0],rmsB=rms[1],rawH=raw[0],rawB=raw[1],altH=mss[0],altB=mss[1],vO=obs*fac,vH=hy*fac,vB=br*fac,vraw=anom*fac,valt=alt*fac,vRO=slopes2[0]*fac,vRH=slopes2[1]*fac,vRB=slopes2[2]*fac,uH=direct[0],uB=direct[1])
def data():
    info,m=tracks()
    level,h=model('H');eta,b=model('B')
    H=track(h,winds());B=track(b,winds())
    assert np.max(abs(H(364)-[91.3118113,-34.5084086]))<2e-5
    assert np.max(abs(B(364)-[92.2279612,-35.6318592]))<2e-5
    where={'FD':P,'H':H,'B':B}
    for k,(t,x,y,z,alt) in sorted(info.items()):
        md=m(x,y)
        mask=(x>=87.05)&(x<=99)&(y>=-39.9)&(y<-30)
        coords=np.column_stack((t,y,x))[mask]
        fields=np.column_stack((level(coords),eta(coords)))
        uv=np.stack((h(coords),b(coords)),axis=1)
        if mask.sum():yield (t[mask],x[mask],y[mask],z[mask],md[mask],alt[mask],k,fields,uv),where
def main():
    out=[];inventory=[]
    for z,where in data():
        t,x,y,_,_,_,k,_,_=z
        for wh in where:
            pos=where[wh];d=inkm(x,y,pos(t).T if callable(pos)else pos)
            j=d.argmin()
            inventory.append(dict(track=k,where=wh,n200=int((d<=200).sum()),near=d[j],x=x[j],y=y[j],utc=(zero+dt.timedelta(hours=t[j])).isoformat()))
            out.extend(assess(z,wh,where,[100,50,150]))
    print('rows',len(out))
    write('pass',out);write('inventory',inventory)
    for zone in where:
        for radius in [100,50,150]:
            r=[rec for rec in out if rec['where']==zone and rec['radius']==radius]
            print(zone,radius,len(r),'height mean',np.mean([[x['rmsH'],x['rmsB']] for x in r],axis=0),'slope MAE',np.mean([[abs(x['vH']-x['vO']),abs(x['vB']-x['vO'])] for x in r],axis=0))
if __name__=='__main__':main()
