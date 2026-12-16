# Same model with a 24.4 degree nominal command, retaining the study's 25-degree turn fuel penalty.
import route,overpass
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from itertools import product
import csv
tag='image_35.6S'
d=route.tracks[tag]
dur=180
def objective(x):
 p,_=overpass.model(dict(d,offset=x[0],straight_leg_min=d['straight_leg_min']+x[1]/60),dur,limit=15,command=24.4)
 return (p[:2]-overpass.target)*[111195,110700]
def jac(x):
 return np.array([(objective(x+h)-objective(x-h))/.02 for h in [.01*np.array([1,0]),.01*np.array([0,1])]]).T
if __name__=='__main__':
 r=least_squares(objective,[0.,0.],jac=jac,bounds=(-15,15),max_nfev=30)
 print('fit',r.x,r.fun,flush=True)
 with open('conservative.csv','w') as f:
  w=csv.writer(f);w.writerow('entry_delay_s additional_leg_s exit_shift_s miss_m bto_rms bfo_rms fuel_proxy arc7_lat arc7_lon'.split())
  for z in np.arange(-10,10.25,.5):
   v=route.run(d,dur,*r.x,60,exitshift=z,command=24.4)
   w.writerow([*r.x,z,*v[:6]])
   print(z,*np.round(v[1:5],4),flush=True)
