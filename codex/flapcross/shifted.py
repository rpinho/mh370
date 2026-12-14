from fit import *
import os,sys
from pathlib import Path
def run():
 idx,days,D,O,*_=map(np.array,zip(*paired(7,3,52,532)))
 beta=fit(D,O)
 out=Path.cwd()
 os.chdir('../../flapshipflow/src');sys.path.insert(0,'.')
 import hycom as hy
 from test import interp,field,RGI
 raw=list(csv.DictReader(open('profiles.csv')))
 ix=np.array([int(r['index'])-1711961 for r in raw])
 near=np.array([r['local']=='1'for r in raw])
 assert ok[ix,0].all() and min(ix)>=n and max(ix)==len(t)-1
 obs=u[ix,0]
 assert np.max(abs(obs.imag-[float(r['observed_e']) for r in raw]))<1e-6
 corrected=(obs-beta*s[ix])/(1-beta)
 time=t[ix]-day('2014-11-01')
 V=field()
 H=np.concatenate([hy.decode((Path('data')/f'h{a}').read_bytes(),b-a)for a,b,_ in hy.urls()])
 grid=RGI((hy.tm[hy.first:hy.last],hy.depth[14:16],hy.lat[hy.j:hy.l+1],hy.lon[hy.i:hy.k+1]),H)
 def velocity(k,z,dx,step):
  if not dx:r=grid(np.c_[time+k,np.full(len(time),z),y[ix],x[ix]])
  else:r=interp(V,time+k,x[ix],y[ix],z,dx,step)
  return r[:,1]+1j*r[:,0]
 opt={name:np.stack([velocity(d,z,dx,step)for d in range(-7,8)]) for name,z,dx,step in [('BRAN',52.34,1,1),('HYCOM',52.34,0,0),('BRAN_sparse',52.34,4,3),('BRAN_surface',2.5,1,1)]}
 results=[]
 for tags in [('BRAN','HYCOM'),tuple(opt)]:
  m=np.logical_and.reduce([np.isfinite(opt[k]).all(0)for k in tags])
  for near0 in (True,False):
   q=m&(near==near0)
   assert not q[-1] and np.isfinite(corrected[q]).all()
   if near0 and len(tags)==2:assert q.sum()==155
   for tag in tags:
    for mode,data in [('raw',obs),('adjusted',corrected)]:
     o=data[q];v0=opt[tag][:,q];v1=v0[7]
     err=abs(v0-o).mean(1)
     lo=np.floor((x[ix][q]-48)*10)
     def bylon(z):return np.stack([z[...,lo==k].mean(-1) for k in np.unique(lo)],axis=-1)
     sub=abs(bylon(v0)-bylon(o)).mean(1)
     results.append([len(tags),int(near0),tag,mode,q.sum(),o.imag.mean(),v1.imag.mean(),abs(o).mean(),err[7],np.median(np.delete(err,7)),sum(np.delete(err,7)<=err[7]),len(np.unique(lo)),sub[7],sum(np.delete(sub,7)<=sub[7]),sum(o.imag*v1.imag>0)])
 with open(out/'shifted.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('panel near name mode n observed_e predicted_e zero mae shift_median ge segments segment_mae segment_ge agree_e'.split());w.writerows(results)
if __name__=='__main__':run()
