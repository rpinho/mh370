"""Exploratory geographic sensitivity. Crossing the southern vs western edge is not exchangeable."""
import csv,numpy as np
from run import SITES
from tests import coast
def groups(phi,lon,eps):
 return np.where(phi<=-35+eps,0,np.where(lon<=110+eps,1,2))
def main():
 rows=[r for r in csv.DictReader(open('ids.csv'))if r['x']=='110' and r['off']=='1']
 yy=np.array([float(r['lat'])for r in rows]);xx=np.array([float(r['lon'])for r in rows])
 sums=np.array([[1,int(r['hit']),int(r['unknown'])]for r in rows])
 with open('boundary.csv','w') as f:
  w=csv.writer(f)
  w.writerow('eps case site edge obs_n obs_hit obs_unk model_n model_hit'.split())
  for case,a in np.load('points.npz').items():
   if case.startswith('flap'):continue
   for eps in [.1,.25,.5]:
    idx=groups(yy,xx,eps)
    assert len(idx)==115
    for site,z in zip(SITES,a):
     valid=z[z[:,7]<=358]
     hit=coast(valid)&(valid[:,2]<=valid[:,7]+150)
     ix=groups(valid[:,9],valid[:,8],eps)
     for j,title in enumerate(['south','west','other']):
      w.writerow([eps,case,site,title,*sums[idx==j].sum(axis=0),sum(ix==j),sum((ix==j)&hit)])
if __name__=='__main__':main()
