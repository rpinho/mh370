import numpy as np,csv
from nulls import norm
# Exploratory proxy stress test, fixed regular cadence with random phase, two fixes on each side.
# This is not the NOAA heavy-tail maximum likelihood smoother.
def test():
 n=8192;rng=np.random.default_rng(36001)
 with open('fourfix.csv','w') as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['cadence_h','memory_horizon','recent_ratio','gap_ratio','n'])
  for step in [1,1.5,3,6,9,12,18,24]:
   phase=rng.random(n);q=rng.normal(size=(n,int(36//step)+6,2)).cumsum(axis=1)
   def local(t):
    v=(t+12)/step+phase;ix=np.floor(v).astype(int)
    residual=v-ix-.5
    a=q[np.arange(n)[:,None],ix[:,None]+np.arange(4)]
    # LS line evaluated in the units of the knot spacing
    return a.mean(axis=1)+residual[:,None]*np.sum(a*np.array([-.3,-.1,.1,.3])[None,:,None],axis=1)
   now=local(0);r=now-local(-6);g=local(-6)-local(-12)
   for h in [3,6,12,24]:
    y=local(h)-now;den=norm(y).mean()
    wr=norm(y-r*h/6).mean()/den;wg=norm(y-g*h/6).mean()/den
    w.writerow([step,h,round(wr,5),round(wg,5),n])
    if step<=3 and h==6:assert wg>1
if __name__=='__main__':test()
