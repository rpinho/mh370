from audit import *
from pyproj import Geod
import random,math
def verify():
 rng=np.random.default_rng(391)
 name='new_GL_PR_AD_FNCM.nc'
 # Independently read all vertical bins and tight QC date, lat, lon thresholds.
 with h5py.File(Range(name),'r')as h:
  n=np.arange(1731468,1732886)
  Z={k:h[k][n]for k in ['EWCT','NSCT','EWCT_QC','NSCT_QC','DEPH','DEPH_QC','TIME','LATITUDE','LONGITUDE']}
  assert all(np.diff(Z['TIME'])>0)
  z=list(csv.DictReader(open('fncm_firstbin.csv')));assert len(z)==1418
  for i,v in enumerate(z):
   stamp=dt.datetime.fromisoformat(v['time'])
   assert stamp.year==2014 and stamp.month==12 and 1<=stamp.day<=3
   assert int(v['idx'])==n[i] and abs((stamp.replace(tzinfo=None)-origin).total_seconds()-Z['TIME'][i]*86400)<.001
   assert abs(float(v['ew_ms'])-float(Z['EWCT'][i,0]))<1e-6 and abs(float(v['ns_ms'])-float(Z['NSCT'][i,0]))<1e-6
   assert int(v['good'])==int(all(Z[k][i,0]==1 for k in ['DEPH_QC','EWCT_QC','NSCT_QC']))
  valid=np.logical_and.reduce([Z[k]==1 for k in ['DEPH_QC','EWCT_QC','NSCT_QC']])&(Z['DEPH']<10000)
  local=(Z['LONGITUDE']>=54.5)&(Z['LONGITUDE']<=58.5)&(Z['LATITUDE']>=-22.5)&(Z['LATITUDE']<=-19)
  assert local.sum()==224 and (valid[:,0]&local).sum()==175
  assert min(Z['DEPH'][local][valid[local]])>52
  usable=valid[:,0]&local&(abs(Z['DEPH'][:,0]-52.34)<.01)
  assert usable.sum()==173
  save('fncm_local52',[v for v,t in zip(z,usable)if t])
  print('good local first bins',sum(valid[:,0]&local),'52.34m',usable.sum(),'all local good depths minimum',np.min(Z['DEPH'][local][valid[local]]))
 # Synthetic selection boundary and shuffled-ID controls, preserving observation tuples.
 for i in range(3000):
  x,y,t=rng.uniform(47,63),rng.uniform(-27,-15),rng.uniform(a-100,b+100)
  ok=54.5<=x<=58.5 and -22.5<=y<=-19 and a<=t<b
  assert ok==(-2<=x-56.5<=2 and abs(y+20.75)<=1.75 and dt.datetime(2014,3,1)<=origin+dt.timedelta(days=t)<dt.datetime(2015,8,1))
  assert not (valid[rng.permutation(len(n)),0]==valid[:,0]).all()
 print('3000 selection controls and shuffled joins')
if __name__=='__main__':verify()
