from score import *
rng=np.random.default_rng(32911)
# Independent exact non-constant velocity solution dy/dt = (y+6)/M scaled.
X=Y=np.array([-10.,10.]);T=np.array([0.,4.])
a=np.zeros((2,2,2,2));a[:,:,0,1]=[-4,16];a[:,:,1,1]=[-4,16]
wind=Grid(X,Y,T,0*a);sea=Grid(X,Y,T,a)
pos=rng.uniform(-2,2,(4096,2))
ex=pos.copy();ex[:,1]=(pos[:,1]+6)*np.exp(86400/111195.0802335329*.5)-6
last=100
for h in [.25,.125,.0625,.03125]:
 ans=rk((sea,wind),wind,0,pos,0,.5,h)
 assert not ans[:,3].any() and (ans[:,0]==pos[:,0]).all()
 err=abs(ans[:,:2]-ex).max();assert err<last/12;last=err
assert err<2e-8
print('4096 exact paths. final max degrees',err)
# Time-varying constant field plus wind and wave.
a[:]=0;a[1,:,:,1]=1
sea=Grid(X,Y,T,a);a=a.copy();a[:,:,:,1]=2;extra=Grid(X,Y,T,a)
for m,r in enumerate([0,.012,1]):
 ans=rk((sea,extra),extra,m,pos,0,1,.125)
 assert np.max(abs(ans[:,1]-pos[:,1]-(1/8+2*r)*86400/111195.0802335329))<1e-12
p=pos.copy();p[:,0]=20
assert np.all(rk((sea,wind),wind,0,p,0,1,.25)[:,3]==1)
a[:]=np.nan;dry=Grid(X,Y,T,a)
assert np.all(rk((dry,wind),wind,0,pos,0,1,.25)[:,3]==2)
# Read original Python midpoint integration independently.
ids={(x['id'],x['day']):i for i,x in enumerate(items)}
errors=[];matches=0
for r in read('paths'):
 i=ids.get((r['id'],r['day']))
 if i is None or int(r['model'])>2:continue
 ax=r['axis']+{'0':'','-1':'m','1':'p'}[r['sign']]
 v=traj[i,[30,90].index(int(r['days'])),int(r['model']),[.25,.125].index(float(r['h'])),labels.index(ax)]
 assert int(r['stop'])==int(v[3]),(r,v)
 matches+=1
 if v[3]==0:errors.append(float(dist(v[:2],[float(r['lon']),float(r['lat'])])))
print('original matches',matches,'valid',len(errors),'max km',max(errors),'median km',np.median(errors))
assert matches==40*2*3*2*11 and max(errors)<.1
# Substitute actual and false endpoints, independent label exchange.
u=xy[...,0,:][...,None,:];v=xy[...,1:,:]
z=dist(u,v);ok=valid[...,0:1]&valid[...,1:]&(z>.01)
assert ok.sum()>4096
coin=rng.choice([-1.,1.],size=ok.sum());got=vote(coin*z[ok])
assert (got==(coin>0)).all() and abs(got.mean()-.5)<.015
print('synthetic true/decoy',ok.sum(),got.mean())
a0=[r for r in records if r['days']==90 and r['axis']=='A_SE']
assert all(r['n']==16 and r['win']==[.625,.625,.5][r['model']] and r['flips']==0 for r in a0)
