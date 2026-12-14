from datetime import datetime,timedelta
import numpy as np
from pyproj import Geod
from unpack import scan,root
from collections import defaultdict
centers=np.array([[93.8339897,-34.1742288],[93.827793,-34.1694478]])
origin=centers.mean(axis=0)
geo=Geod(ellps='WGS84')
epoch=datetime(2014,12,1)
def stamp(t):return (epoch+timedelta(hours=float(t))).isoformat(timespec='seconds')
def xy(ll,az=44.5):
    h,_,s=geo.inv(*np.broadcast_to(origin,ll.shape).T,*ll.T)
    r=np.deg2rad(h-az)
    return np.column_stack([s*np.cos(r),s*np.sin(r)])/1852
def line(t,p,gap=2.5):
    # Nearest station crossings, continuous legs and orientation. Across positive to SE.
    dt=np.diff(t)
    delta=np.diff(p,axis=0)
    hdg=np.degrees(np.arctan2(delta[:,1],delta[:,0]))
    speed=np.linalg.norm(delta,axis=1)/np.maximum(dt,1e-8)
    good=(abs((hdg+90)%180-90)<=10)&(dt>0)&(dt<=gap)&(speed>=1)&(speed<=6)
    along=p[:,0]
    for i in np.flatnonzero((along[:-1]<=0)!=(along[1:]<=0)):
        f=-along[i]/delta[i,0]
        u=t[i]+dt[i]*f
        v=p[i,1]+delta[i,1]*f
        a,b=i,i+1
        if good[i]:
            while a>0 and good[a-1] and delta[a-1,0]*delta[i,0]>0:a-=1
            while b<len(t)-1 and good[b] and delta[b,0]*delta[i,0]>0:b+=1
        yield int(i),int(a),int(b),u,v,(hdg[i]+44.5)%360,speed[i],bool(good[i])
def valid(c):
    i,a,b,u,v,h,s,ok=c
    return ok and abs(v)<=2 and b-a>=2
def verify():
    rng=np.random.default_rng(4405)
    n=4096
    t=np.arange(8.)
    u=rng.uniform(2.1,4.9,(n,1))
    v=rng.uniform(-1.95,1.95,(n,1))
    ang=np.deg2rad(rng.uniform(-9.9,9.9,(n,1)))
    dx=(t-u)*rng.uniform(1.1,5.7,(n,1))*rng.choice([-1,1],(n,1))
    dy=v+dx*np.tan(ang)
    assert all(any(valid(c) for c in line(t,np.c_[x,y])) for x,y in zip(dx,dy))
    assert not any(any(valid(c) for c in line(t,np.c_[x,y+5])) for x,y in zip(dx,dy))
    assert not any(any(valid(c) for c in line(t,np.c_[y,x])) for x,y in zip(dx,dy))
    p=np.stack([dx,dy],axis=2)
    m=rng.permuted(np.broadcast_to(np.arange(8),(n,8)),axis=1)
    shuffled=np.take_along_axis(p,m[:,:,None],axis=1)
    raw=sum(any(valid(c) for c in line(t,s)) for s in shuffled)
    residual=np.linalg.norm(shuffled[:,2:]+shuffled[:,:-2]-2*shuffled[:,1:-1],axis=2).max(axis=1)
    clean=sum(any(valid(c) for c in line(t,s)) for s in shuffled[residual<.5])
    print('injections 4096/4096, offset and wrong-axis nulls 0/4096 each; arbitrary shuffled false local crossings',raw,'full-run acceleration screened',clean)
    assert clean<=2
    assert not any(valid(c) for c in line(np.array([0.,4.,5.]),np.array([[-2.,0.],[1.,0.],[4.,0.]])))
def read(label):
    _,got,n,ok,rows=scan(root/f'aisphase/raw/{label}.zip')
    assert ok and got==n
    tracks=defaultdict(list)
    skipped=0
    for k,x,y,s,h,v in rows:
        if ':' not in s:
            skipped+=1
            continue
        tm=datetime.strptime(s,'%d/%m/%Y %I:%M:%S %p' if s.endswith(('AM','PM')) else '%d/%m/%Y %H:%M:%S')
        tracks[k].append(((tm-epoch).total_seconds()/3600,x,y,h,v))
    print(label,got,len(rows),len(tracks),'date only skipped',skipped)
    return [np.array(sorted(set(a))) for a in tracks.values() if len(a)]
if __name__=='__main__':verify()
def analyze(label):
    tracks=read(label)
    store=[]
    for tr in tracks:
        t=tr[:,0]; p=xy(tr[:,1:3])
        d=np.linalg.norm(p,axis=1)
        if d.min()<=10:print('within 10 NM',stamp(t[d.argmin()]),round(float(d.min()),3),int((d<=10).sum()))
        if len(tr)<2:continue
        for gap in [2.5,3.5]:
            for c in line(t,p,gap):
                i,a,b,u,v,h,s,ok=c
                if abs(v)>10:continue
                if gap==3.5 and not (t[i+1]-t[i]>2.5 or (ok and b-a>=2)):continue
                store.append((u,gap,c,tr,p))
    for _,gap,c,tr,p in sorted(store,key=lambda z:z[0]):
        i,a,b,u,v,h,s,ok=c
        print('cross',gap,stamp(u),'offset m',round(v*1852,1),'course and kt',round(h,2),round(s,2),'dt',round(tr[i+1,0]-tr[i,0],3),'n',b-a+1,'good',ok,'valid',valid(c))
        if abs(v)<=2 and gap==2.5:
            for j in range(max(0,i-4),min(len(tr),i+6)):print('   ',stamp(tr[j,0]),p[j].round(4),tr[j,3:])
    return tracks,store
if __name__=='__main__':
    print('centers m',xy(centers)*1852)
    for label in ['2014-12','2014-11','2015-01']:analyze(label)
