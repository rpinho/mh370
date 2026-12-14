"""Independent projection, pairing and geography checks. Angle conventions in README."""
from paired import project
import numpy as np
import json
from geographiclib.geodesic import Geodesic

def read(name):
    return np.genfromtxt(name+'.csv',delimiter=',',names=True)
def maxabs(x):
    return np.max(np.abs(x))
def close(x,y,tol=1e-9):
    assert maxabs(x-y)<tol
def pct(x,qs=[5,50,95]):
    return np.percentile(x,qs,axis=0).round(4)
def center(x):
    return x-x.mean(axis=-1,keepdims=True)
def slope(z,lat):
    return (z*center(lat)).sum(axis=-1)/(center(lat)**2).sum()
rng=np.random.default_rng(20261213)
# Inject independent normal and tangential displacements using polar conversion.
n=8192
a=rng.uniform(-np.pi,np.pi,n)
d=rng.uniform(1,150,n)
b=rng.uniform(-np.pi,np.pi,n)
u,v=project(d*np.sin(a+b),d*np.cos(a+b),a)
close(u,d*np.cos(b))
close(v,d*np.sin(b))
assert (abs(np.hypot(u,np.roll(v,1))-d)<1e-8).sum()==0
assert maxabs(np.hypot(u,-v)-d)<1e-9   # radial data cannot identify signed tangent
# Simulated zero, planted drift and scrambled geography trials.
lat=np.array([-20.,-25.,-30.,-34.,-38.,-40.])
N=4096
zeros=rng.normal(0,1,(N,6))
signal=zeros+lat*.75
close(slope(signal,lat)-slope(zeros,lat),np.full(N,.75))
shuffled=np.take_along_axis(signal,rng.random(signal.shape).argsort(axis=1),axis=1)
assert abs(slope(shuffled,lat).mean())<.03 and abs(slope(zeros,lat).mean())<.01
print('Synthetic projection 8192/8192 exact incl signs, no mismatched radius pairs passed.')
print('4096 synthetic latitude slopes means null/planted/permuted',np.round([slope(w,lat).mean() for w in [zeros,signal,shuffled]],4))

raw=read('paired')
P=raw.reshape(150,2)
G=read('crossed').reshape(100,6,2)
C=read('calm').reshape(100,2,2)
S=read('still').reshape(6,6,2)
R=read('refined').reshape(30,2)
for group in (P,G,C,S,R):
    assert np.all(group['bank_deg'][...,0]>0)
    close(group['bank_deg'][...,0],-group['bank_deg'][...,1])
    close(group['along_ne_nm'],-group['along_sw_nm'])
    close(group['range_nm'],np.hypot(group['across_nm'],group['along_sw_nm']))
    close(group['range_nm'],np.hypot(group['east_nm'],group['north_nm']))
    angle=np.arctan2(group['east_nm'],group['north_nm'])-np.deg2rad(group['az_deg'])
    close(group['along_sw_nm'],group['range_nm']*np.sin(angle))
    close(group['across_nm'],group['range_nm']*np.cos(angle))
    close((group['az_deg']+group['turn_deg']-group['heading_deg']+180)%360-180,0)
    assert not group['breakup'].any()
    for name in ['draw','alt_ft','mach','mass_kg','cd0','oswald','cd_inlet','cd_rat','cas_kt']:
        close(np.ptp(group[name].reshape(len(group),-1),axis=1),0)
close(G['lat'],lat[None,:,None])
close(G['bank_deg'],G['bank_deg'][:,:1,:])
close(C['bank_deg'],G['bank_deg'][:,:1,:])
for name in ['across_nm','along_sw_nm','turn_deg']:
    close(np.ptp(S[name],axis=1),0)
    for vec in [S,C]:
        close(vec[name][...,0],vec[name][...,1]*(1 if name=='across_nm' else -1))
    delta=maxabs(R[name]-P[::5][name])
    assert delta<.001
    print('Half-step max difference',name,round(delta,7))
print('Reference 150 original Model A rows matched exactly in across, range, time and flags')
reference=json.load(open('reference.json'))
for j,name in [('cross_arc_nm','across_nm'),('ground_range_nm','range_nm'),('flight_time_s','time_s'),('structural_breakup','breakup'),('vmo_mmo_exceeded','exceed')]:
    assert np.array_equal(P[name][:,0],[r[j] for r in reference['A']])
print('Model C 2000 original scalar-only p05/50/95 NM',pct(reference['C']))
for r in raw:
    geo=Geodesic.WGS84.Inverse(r['lat'],r['lon'],r['end_lat'],r['end_lon'])
    close(geo['s12']/1852,r['range_nm'])
    angle=np.deg2rad(geo['azi1']-r['az_deg'])
    close(geo['s12']*np.sin(angle)/1852,r['along_sw_nm'])
print('WGS84 endpoint inverse checks 300/300. No solver flags in original or mirrored runs',raw['exceed'].sum(),raw['breakup'].sum())
for label,w in [('positive',P[:,0]),('negative',P[:,1]),('equal',raw)]:
    x,y=w['across_nm'],w['along_sw_nm']
    print(label,'n',len(x),'exceeding one full unwrapped turn',sum(abs(w['turn_deg'])>=360))
    for name in ['across_nm','along_sw_nm','range_nm','turn_deg']:
        print(name,'min/05/50/95/99/max',pct(w[name],[0,5,50,95,99,100]))
    print('abs tangent 05/50/95',pct(abs(y)),'abs tangent > abs projection',sum(abs(y)>abs(x)))
    for cut in [10,25,50]:
        print('cut / count within strip / disk',cut,sum(abs(x)<=cut),sum(w['range_nm']<=cut))
    print('Pearson across/along, across/latitude, along/latitude',np.corrcoef([x,y,w['lat']])[np.triu_indices(3,1)].round(4))
    print('abs tangent for |across|<=10',pct(abs(y[abs(x)<=10])),'max',round(max(abs(y[abs(x)<=10])),4))
for k in ['across_nm','along_sw_nm','range_nm']:
    z=G[k]
    print(k,'array of site means for positive/negative signs',z.mean(0).T.round(3))
    print('balanced signs',z.mean((0,2)).round(3))
    print('mean paired south minus north differences by sign',(z[:,-1]-z[:,0]).mean(0).round(3))
print('Matched endpoint separations p05/50/95 NM',pct(np.hypot(np.diff(P['east_nm']).ravel(),np.diff(P['north_nm']).ravel())))
T=G['along_sw_nm'].mean(axis=2)
D=T[:,-1]-T[:,0]
s=slope(T,lat)
U=rng.integers(0,len(T),size=(8192,len(T)))
print('SW 40S minus 20S, mean/95% paired MC bootstrap',round(D.mean(),5),pct(D[U].mean(1),[2.5,97.5]))
print('SW per northward degree mean slope/95% MC bootstrap',round(s.mean(),5),pct(s[U].mean(1),[2.5,97.5]))
out=[]
for _ in range(64):
    ix=rng.random((128,len(T),6)).argsort(axis=2)
    out.extend(slope(np.take_along_axis(T[None,:,:],ix,axis=2),lat).mean(1))
print('8192 scrambled sites 95% slope interval, count as extreme',pct(out,[2.5,97.5]),sum(abs(np.asarray(out))>=abs(s.mean())))
print('Calm endpoints max abs sign-balanced SW (nm)',maxabs(C['along_sw_nm'].mean(axis=2)))
# Preserve pair dependence between signs, shuffle complete tangent pairs within site.
idx=np.tile(np.arange(150),(8192,1))
for value in lat:
    which=np.where(P['lat'][:,0]==value)[0]
    idx[:,which]=which[rng.random((len(idx),len(which))).argsort(axis=1)]
d=np.hypot(P['across_nm'][None,:,:],P['along_sw_nm'][idx])
counts=(d<=25).sum((1,2))
med=np.median(d,(1,2))
print('Paired actual median and disk <=25',round(np.median(raw['range_nm']),5),sum(raw['range_nm']<=25))
print('8192 within-site pair shuffles 2.5/50/97.5 median and disk counts',pct(med,[2.5,50,97.5]),pct(counts,[2.5,50,97.5]))
print('shuffled median <= actual, counts >= actual',sum(med<=np.median(raw['range_nm'])),sum(counts>=sum(raw['range_nm']<=25)))
