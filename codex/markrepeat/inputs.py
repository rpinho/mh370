from pathlib import Path
import numpy as np,sys,os,csv
from scipy.special import ndtr
from pyproj import Geod
root=Path(__file__).resolve().parent
os.chdir(root/'../../markgrid/src')
sys.path.insert(0,str(Path.cwd()))
import grid as g
a=g.read('bto_bfo_unblind')['by_mode_solvers']
mu=[a[k]['tempered_smc']['arc7_lat_p50'] for k in ('const_true_track','single_turn','const_true_heading')]
os.chdir(root)
def cdf(lat):
    return sum(p*ndtr((lat-m)/sd) for p,m,sd in zip([.45,.4,.15],mu,[.4,.85,.35]))
def shifted(offset,site=None):
    edges=np.interp(g.s[:,None]-offset[None,:],g.dist,g.la)
    if site is not None:
        ix=np.searchsorted(sites,site)
        assert np.array_equal(sites[ix],site)
        edges=np.clip(edges,limits[ix],limits[ix+1])
    return np.diff(cdf(edges),axis=0)
def binids(x):
    j=np.searchsorted(g.d,x,side='right')-1
    j[x==g.d[-1]]=len(g.d)-2
    return np.where((j>=0)&(j<len(g.d)-1),j,len(g.d)-1)
def scatter(cols,j):
    out=np.zeros((len(g.d),len(g.s)-1))
    np.add.at(out,j,cols.T)
    return out[:-1].T
def write(name,header,rows):
    with open(name+'.csv','w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(header.split())
        writer.writerows(rows)
def load(name):
    z=np.genfromtxt(name+'.csv',delimiter=',',names=True)
    assert (z['bank_deg'][::2]>0).all() and np.array_equal(z['bank_deg'][::2],-z['bank_deg'][1::2])
    assert np.array_equal(z['draw'][::2],z['draw'][1::2])
    assert np.array_equal(z['lat'][::2],z['lat'][1::2])
    assert np.allclose(z['along_ne_nm'],-z['along_sw_nm'])
    return z
sites=np.array([-40.,-38.,-34.,-30.,-25.,-20.])
limits=np.r_[-90,(sites[:-1]+sites[1:])/2,90]
SITES=[(43,8),(61,14)]
S,N=[Geod(ellps='WGS84').inv(np.full(g.x.size,g.x[5*i+2,5*j+2]),np.full(g.y.size,g.y[5*i+2,5*j+2]),
     g.x.ravel(),g.y.ravel())[2].reshape(g.x.shape)<=100000 for i,j in SITES]
w=shifted(np.array([0.]))[:,0]
spiral=np.outer(w,np.diff(ndtr((g.d-6.97)/5.6)))
gauss=np.outer(w,np.diff(ndtr((g.d-11.91)/14)))
assert np.max(abs(.75*spiral+.25*gauss-g.A))<1e-13
def masks():
    slope,vis,strip,outline,near=np.load('../../markalltiles/src/terrain.npy').astype(float)
    def pod(q,maxp,mid,soft):return q*maxp/(1+np.exp((np.nan_to_num(slope)-mid)/soft))
    base=(1-pod(vis,.9,15,3.5))*(1-pod(near,.90,18,4))
    return {k:(base*(1-pod(x,.85,18,4))).mean(2)for k,x in [('strip',strip),('outline',outline)]}
B=np.load('../../markflowpath/src/45_75.npy')
modes={'none':np.ones_like(g.L),'all':g.L,'no_barnacle':g.wa*g.wind}
