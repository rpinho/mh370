import trajectory as tr,winds2
from trajectory import np,G,re,csv
start=tr.start;end=tr.end
tr.file=lambda v:re.sub(r'^(\[\d+\])\[0\](\[\d+\])',r'\1\2',winds2.file(v),flags=re.M)
R={'R1':tr.w,'R2':tr.make()[1]}
def velocity(t,p,k):
    a=np.column_stack([np.full(len(p),t),p[:,1],p[:,0]])
    v=tr.c(a);u=tr.w(a)
    return v+u*k[:,0:1]+np.column_stack([u[:,1],-u[:,0]])*k[:,1:2]
def flow(t,p,k):
    v=velocity(t,p,k);phi=np.radians(p[:,1]);e=0.00669437999014
    w=1-e*np.sin(phi)**2;rn=6378137/np.sqrt(w)
    return np.degrees(3600*v/np.column_stack([rn*np.cos(phi),rn*(1-e)/w]))
def move(p,d):
    return np.column_stack(G.fwd(*p.T,np.degrees(np.arctan2(*d.T)),np.linalg.norm(d,axis=1))[:2])
def offset(p,q):
    x,y,z,w=np.broadcast_arrays(p[...,0],p[...,1],q[...,0],q[...,1])
    a,_,s=G.inv(x,y,z,w)
    return np.stack([np.sin(np.radians(a))*s,np.cos(np.radians(a))*s],axis=-1)
def run(tag,p,k,t0=start,t1=end,h=1.,geo=False,track=False):
    tr.w=R[tag]
    tr.flow=flow
    if not geo:return tr.run(p,k,t0,t1,h,track=track)
    assert not track
    ts=np.linspace(t0,t1,int(np.ceil(abs(t1-t0)/h))+1)
    for t,dt in zip(ts,np.diff(ts)):
        half=move(p,1800*dt*velocity(t,p,k))
        p=move(p,3600*dt*velocity(t+.5*dt,half,k))
    return p
def diameter(p):
    return 1000*tr.dist(p[...,None,:,:],p[...,:,None,:]).max(axis=(-1,-2))
def write(f,data):
    with open(f+'.csv','w',newline='') as out:
        w=csv.DictWriter(out,fieldnames=data[0].keys())
        w.writeheader();w.writerows(data)
