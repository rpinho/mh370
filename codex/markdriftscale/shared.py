import csv,sys
import numpy as np
from pyproj import Geod
from scipy.spatial import cKDTree
from scipy.optimize import minimize_scalar
from scipy.sparse import csr_matrix
sys.path.insert(0,'../../markwindref/src')
from model.model_a_gdp import ModelAGDP,GDPGrid
data='../../markwindref/src/raw/gdp_tracks_io_2005_2024.npz'
geo=Geod(ellps='WGS84')
w=np.array([[float(r['lon_east_deg']),float(r['lat_deg'])] for r in csv.DictReader(open('../../flaparcsource/src/grid.csv')) if r['within_description']=='True'])
assert len(w)==29 and w[-1,1]==-39.
az,_,lenm=geo.inv(*w[:-1].T,*w[1:].T)
along=np.r_[0,lenm.cumsum()/1000]
def line(s):
    s=np.asarray(s)
    assert np.all((s>=0)&(s<=along[-1]))
    i=np.minimum(np.searchsorted(along,s,side='right')-1,len(az)-1)
    return geo.fwd(w[i,0],w[i,1],az[i],(s-along[i])*1000,return_back_azimuth=False)
def chord(x,y):
    t,a=np.deg2rad([x,y]);e=1-(1-1/298.257223563)**2
    r=6378.137/np.sqrt(1-e*np.sin(a)**2)
    return np.stack([r*np.cos(a)*np.cos(t),r*np.cos(a)*np.sin(t),r*(1-e)*np.sin(a)],axis=-1)
def grid(a,b):
    return GDPGrid(np.arange(-48.,6.,2.)+a,np.arange(16.,120.,2.)+b)
def trial(x,y,azimuth):
    loc=[[x,y]]
    for km in [125.,500.]:
        for sign in [-1.,1.]:
            p=geo.fwd(x,y,azimuth,np.full_like(x,1000*km*sign))
            loc.append(p[:2])
    return np.array(loc).transpose((2,0,1))
def kernel(g,point):
    x,y=point.T
    d=((g.cell_lon-x[:,None])*np.cos(np.radians(y[:,None])))**2+(g.cell_lat-y[:,None])**2
    k=np.exp(-d/12.5)
    return k/(k.sum(axis=1,keepdims=True)+1e-12)
def score(pred):
    raw=np.log(pred[:,0,None]+1e-6)-np.log(pred[:,1:]+1e-6)
    win=.5+.5*np.sign(np.where(abs(raw)<1e-12,0.,raw))
    return np.stack([win,raw],-1)
def step(P,start,target,lags):
    uniq,lookup=np.unique(start,return_inverse=True)
    lookup=lookup.reshape(start.shape)
    x=np.eye(len(P))[uniq]
    T=csr_matrix(P.T)
    for j in range(1,max(lags)+1):
        x=(T@x.T).T
        if j not in lags:continue
        assert np.max(abs(x.sum(axis=1)-1))<1e-10 and np.min(x)>=0
        K=target[j]
        idx=np.where(np.isfinite(K[:,0]))[0]
        vals=np.full(start.shape,np.nan)
        vals[idx]=np.einsum('ijk,ik->ij',x[lookup[idx]],K[idx])
        yield j,vals,x
def write(name,header,rows):
    with open(name+'.csv','w') as f:
        C=csv.writer(f,lineterminator='\n');C.writerow(header.split())
        for r in rows:C.writerow(['' if isinstance(q,(float,np.floating)) and np.isnan(q)
              else f'{q:.9f}' if isinstance(q,(float,np.floating)) else q for q in r])
