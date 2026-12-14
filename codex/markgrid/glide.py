from grid import *
from config import *
import sys
sys.path.insert(0,str(root))
from src.engines import VectorizedRK4Engine,NCEPAtmosphere,ARCS_2_TO_7,GAMMA_AIR,R_AIR,_ground_velocity_from_track,_lat_lon_rates
atm=NCEPAtmosphere(str(root/'data/raw/ncep_r2_20140307_08.npz'))
eng=VectorizedRK4Engine(atm)
def run(c):
 m=v['model_class']==c;g=np.load(c+'.npz');p=g['p']
 a,b=v['arc7_lat'][m],v['arc7_lon'][m]
 fl=p[:,4 if c==classes[0] else 5]
 start=ARCS_2_TO_7[-1].t_utc_hr
 if c==classes[1]:
  u,w,T=atm.query(start,fl,a,b)
  ve,vn=_ground_velocity_from_track(.8*np.sqrt(GAMMA_AIR*R_AIR*T),np.deg2rad(p[:,2]),u,w)
  da,db=_lat_lon_rates(a,ve,vn)
  a=a+45*da;b=b+45*db;start+=45/3600
 def final(h):
  return np.array(eng._simulate_glide(start,a,b,fl,np.deg2rad(p[:,2]+h),p[:,-2])[:2]).T
 xy=final(p[:,-1])
 dif=np.abs(xy-np.c_[v['end_lat'][m],v['end_lon'][m]])
 print(c,'max baseline diff',dif.max())
 assert dif.max()<.0005 and np.max(abs(final(np.where(p[:,-1]>0,p[:,-1]-90,p[:,-1]+90))-g['shift']))<1e-7
 values=np.arange(-89.5,90,1)
 positions=np.stack([final(h)for h in values])
 return np.concatenate([positions,final(0)[None],g['shift'][None]])
if __name__=='__main__':
 out=np.concatenate([run(c) for c in classes],axis=1)
 assert np.all(v['model_class'][mask]==np.repeat(classes,[2822,2907]))
 print(out.shape,out.min((0,1)),out.max((0,1)))
 np.save('angles.npy',out)
