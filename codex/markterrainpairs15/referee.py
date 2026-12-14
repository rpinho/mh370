"""Independent local inverse geodesic and explicit visibility checks."""
from run import G,P,ALT,write
import csv
import numpy as np

def load(name):
    with open(name) as f:return list(csv.DictReader(f))
def rc(lon,lat):
    x,y=P.transform(lon,lat)
    return ((float(row['y0'])-y)/150.,(x-float(row['x0']))/150.)
def elev(x,y):
    i,j=x.astype(int),y.astype(int)
    r=x-i
    s=y-j
    return (1-r)*((1-s)*z[i,j]+s*z[i,j+1])+r*((1-s)*z[i+1,j]+s*z[i+1,j+1])
sites=load('sites.csv')
obs=load('data/pairs.csv')
sensitivity=load('sensitivity.csv')
geometry=load('geometry.csv')
paths=[]
pairs=[]
count=[]
f=np.linspace(0,1,8193)
for row,site in zip(obs,sites,strict=True):
    k=int(row['index'])
    assert str(k)==site['index'] and int(site['reg_valid'])==15
    a,b=[[float(row[c+t]) for c in ('lon','lat')] for t in ('1','2')]
    az,back,sep=G.inv(*a,*b)
    z=np.load('data/grid%02d.npy'%k).astype(float)
    # Re-evaluate native ground distances via inverse geodesic per sample.
    i,j=np.indices(z.shape)
    lon,lat=P.transform(float(row['x0'])+150*j,float(row['y0'])-150*i,direction='INVERSE')
    record=dict(index=k,i=row['i'],j=row['j'])
    for num,(point,bearing) in enumerate([(a,az),(b,back)],1):
        _,_,dist=G.inv(np.full(z.shape,point[0]),np.full(z.shape,point[1]),lon,lat)
        sample=z[dist<=500]
        record['native'+str(num)]=sample.size
        record['missing'+str(num)]=int(np.isnan(sample).sum())
        record['span'+str(num)]=np.nanmax(sample)-np.nanmin(sample)
        lon1,lat1,_=G.fwd(np.full(f.shape,point[0]),np.full(f.shape,point[1]),np.full(f.shape,bearing),sep*f/2)
        depth=elev(*rc(lon1,lat1))
        assert np.isfinite(depth).all()
        lift=(depth-depth[0])-(depth[-1]-depth[0])*f
        test=dict(index=k,component=row[['i','j'][num-1]],elevation=depth[0],mid=depth[-1])
        for delta in [0,1,5,10]:
            test['height'+str(delta)]=np.max((lift[1:]-(1-f[1:])*delta)/f[1:])
        test['diff']=test['height0']-float(site['h'+str(num)])
        for alt in ALT:
            extra=lift-f*alt
            at=int(np.argmax(extra))
            test['obstruction'+str(alt)]=extra[at]
            test['distance'+str(alt)]=f[at]*sep/2
            test['target_lift'+str(alt)]=np.max(extra[:-1]/(1-f[:-1]))
        paths.append(test)
    pairs.append(record)
for alt in ALT:
    l,r=np.array([[float(s['h1']),float(s['h2'])] for s in sites]).T>alt
    line=[float(r['both']) for r in sensitivity]
    better=np.array(line).reshape(18,15)
    counts=(better>alt).sum(axis=1)
    vals=dict(altitude=alt,both=int((l&r).sum()),one=int((l^r).sum()),neither=int((~l&~r).sum()),
              reg_any=int((counts>0).sum()),reg_all=int((counts==15).sum()))
    for delta in [0,1,5,10]:
        targets=np.array([t['height'+str(delta)] for t in paths]).reshape(18,2)
        vals['geodesic_both_lift'+str(delta)]=int((targets.min(axis=1)>alt).sum())
    assert vals['both']==vals['geodesic_both_lift0']
    count.append(vals)
assert max(abs(r['diff']) for r in paths)<.2
assert len(geometry)==18*21
write('paths.csv',paths)
write('discs.csv',pairs)
write('altitudes.csv',count)
print('Independent dense geodesic nominal heights, maximum discrepancy m',round(max(abs(r['diff']) for r in paths),5))
