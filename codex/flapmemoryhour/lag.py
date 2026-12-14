"""Exploratory discriminator: predict same endpoints using older, separated windows."""
from report import *
def run():
 h=read('zalt');m=scores()
 with open('lag.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['box','hours_since_velocity_window','ids','origins','still6','forecast6','cos6','still24','forecast24','cos24','wins6','wins24'])
  for name,bin in bins(m).items():
   if name not in ['0-25','0-50','50-150']:continue
   sub=bin&(m['flag']==0)
   for gap in range(0,73,6):
    rows=[];n=0
    for id in sorted(set(m['id'][sub])):
     t,p,valid,flag,*_=h[id]
     j=np.flatnonzero(sub&(m['id']==id))
     ix=np.searchsorted(t,m['hour'][j])
     ix=ix[(ix>=78)&(t[ix]-t[ix-78]==78)&(flag[ix-78]==0)]
     if not len(ix):continue
     assert np.all(t[ix+24]-t[ix]==24)
     n+=len(ix)
     az,d=vector(p[ix-gap-6],p[ix-gap]);r=[]
     for horizon in [6,24]:
      truth=p[ix+horizon];u,M=vector(p[ix],truth)
      pred=project(p[ix],az,d,horizon)
      r.extend([M.mean()/1000,dist(truth,pred).mean(),np.cos(np.deg2rad(az-u)).mean()])
     rows.append(r)
    a=np.array(rows)
    w.writerow([name,gap,len(rows),n,*roundr(a.mean(axis=0)),sum(a[:,0]>a[:,1]),sum(a[:,3]>a[:,4])])
if __name__=='__main__':run()
