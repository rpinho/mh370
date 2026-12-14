import numpy as np, csv,json
from scipy.special import ndtr
from scipy.spatial import cKDTree
from scipy.stats import t
from pathlib import Path
from pyproj import Geod
import xml.etree.ElementTree as ET
geo=Geod(a=6371008.8,f=0)
def read(name):return json.loads(Path('raw',name+'.json').read_bytes())
v=np.load('raw/viable_endpoints.npz')
grid=np.load('raw/master_grid_2x2nm.npz')
s,d=[grid[k+'_edges'].astype(float) for k in ('s','d')]
x,y=grid['lon_grid'].astype(float),grid['lat_grid'].astype(float)
assert x.shape==(430,110)
pod=grid['pod_total_ind'].astype(float)
assert np.all((pod>=0)&(pod<=1))
def normal(a):
 assert np.isfinite(a).all() and a.min()>=0 and a.sum()>0
 return a/a.sum()
def blocks(a):return a.reshape(86,5,22,5).sum((1,3))
def frame():
 tree=ET.parse('raw/doc.kml')
 pm,=[r for r in tree.findall('.//{*}Placemark')if r.findtext('{*}name')=='Arc 7 at 20000ft']
 xy=np.array([[float(a) for a in k.split(',')[:2]]for k in pm.findtext('.//{*}coordinates').split()])
 xy=xy[(xy[:,0]>70)&(xy[:,1]>=-43)&(xy[:,1]<=-15)];xy=xy[xy[:,1].argsort()]
 la=np.linspace(xy[0,1],xy[-1,1],14000);lo=np.interp(la,xy[:,1],xy[:,0])
 dist=np.r_[0,geo.inv(lo[:-1],la[:-1],lo[1:],la[1:])[2].cumsum()/1852]
 dist-=np.interp(-35,la,dist)
 return la,lo,dist
la,lo,dist=frame()
def componentA():
 a=read('bto_bfo_unblind')['by_mode_solvers']
 b=read('eof_energy_bounds')['mc_envelope_model_a_ncep']
 l=[a[k]['tempered_smc']['arc7_lat_p50'] for k in ('const_true_track','single_turn','const_true_heading')]
 q=[b[k]['cross_arc']['p50_nm']for k in ('spiral_dive','rat_only_glide')]
 w=np.diff(sum(p*ndtr((np.interp(s,dist,la)-m)/sd)for p,m,sd in zip([.45,.4,.15],l,[.4,.85,.35])))
 z=np.diff(sum(p*ndtr((d-m)/sd)for p,m,sd in zip([.75,.25],q,[5.6,14])))
 return np.outer(w,z)
def xyz(lon,lat):
 p,q=np.deg2rad(lon),np.deg2rad(lat)
 return np.c_[np.cos(q)*np.cos(p),np.cos(q)*np.sin(p),np.sin(q)]
mask=np.isin(v['model_class'],['class2a_full_glide','class2b_rec_glide']);assert mask.sum()==5729
lon,lat,chi,fuel=[v[k][mask]for k in ['end_lon','end_lat','chi2_red','fuel_margin_kg']]
idx=cKDTree(xyz(lo,la)).query(xyz(lon,lat))[1]
def sat(lon,lat):return geo.inv(lon,lat,lon*0+64.467,lat*0+1.648)[2]
ss=dist[idx];dd=np.sign(sat(lon,lat)-sat(lo[idx],la[idx]))*geo.inv(lon,lat,lo[idx],la[idx])[2]/1852
def componentB(width=3,weights=1,coef=6):
 w=normal(weights*np.exp(np.maximum(-coef*(chi-chi.min()),-30)))
 a=np.diff(ndtr((s[:,None]-ss)/width),axis=0)
 b=np.diff(ndtr((d[:,None]-dd)/width),axis=0)
 return (a*w)@b.T
def factors():
 a=read('wa_beach_unblind')['model_c_bayes']['primary_on_model_a']
 b=read('windage_backtrack_unblind')['model_b_preregistered']
 c=read('barnacle_sst_unblind')['targets']['Extended_ATSB_DeDeckker_24_18_25']['C']
 e=read('argo_seal_sst_unblind')['model_c_primary_kn1982_io']['dlat_combined_local']['est']
 k=np.argsort(a['lats'])
 beach=np.exp(np.interp(y,np.array(a['lats'])[k],np.log(np.clip(np.array(a['bf_vs_best'])[k],1e-6,None))))
 wind=t.pdf(y,3,b['combined_mean_lat'],b['combined_sd_lat'])
 barn=t.pdf(y,3,c['mean_lat'],np.hypot(c['sd_lat'],e))
 return beach,wind,barn
wa,wind,barn=factors()
A=componentA();B=componentB()
L=wa*wind*barn
def score(a,b,like=L,c=.25,P=pod,joint=False):
 u=a*like;v=b*like
 if not joint:u=normal(u);v=normal(v)
 r=(1-c)*u+c*v;pre=normal(r);posterior=normal(r*(1-P))
 pdet=(pre*P).sum();q=c*(v*(1-P)).sum()/(r*(1-P)).sum()
 return pre,posterior,pdet,q
if __name__=='__main__':
 print('mass',A.sum(),B.sum(),'evidence ratio',np.sum(B*L)/np.sum(A*L))
 for joint in (False,True):
  pre,post,det,q=score(A,B,joint=joint)
  print(joint,det,q,abs(pre-grid['prior_base']).sum()/2,abs(post-grid['post_base']).sum()/2)
  b=blocks(post);print(np.sort(b.ravel())[-10:],np.unravel_index(b.argmax(),b.shape))
