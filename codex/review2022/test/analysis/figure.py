"""Infer map registration using frame ticks and red marker, independent of any gap mask."""
import numpy as np,pyproj,csv
from scipy.optimize import least_squares
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
def save(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
x=np.array([121,223,325,427,529,632,734,836,939,1041,1143.5,1246,1348.5])
y=np.arange(36,900,122)
cx=976.9693;cy=440.8650
def fit(k):
 tr=pyproj.Transformer.from_crs(4326,32700+k,always_xy=True)
 X,Y=tr.transform(95.3,-33.177)
 def fn(beta):
  x0,y0,sx,sy=beta
  lon=tr.transform(X+(x-x0)*sx,np.full_like(x,Y+(y0-913.5)*sy),direction='INVERSE')[0]
  lat=tr.transform(np.full(len(y),X+(91-x0)*sx),Y+(y0-y)*sy,direction='INVERSE')[1]
  return np.r_[1000*(lon-94.5-np.arange(13)/10),1200*(lat+32.9+np.arange(8)/10)]
 sol=least_squares(fn,[cx,cy,92,92]);x0,y0,sx,sy=sol.x
 def pos(i,j):
  return tr.transform(X+(i-x0)*sx,Y+(y0-j)*sy,direction='INVERSE')
 return dict(zone=k,x0=round(x0,3),y0=round(y0,3),sx=round(sx,4),sy=round(sy,4),rms_px=round(np.mean(sol.fun**2)**.5,4),center_dx_px=round(x0-cx,2),center_dy_px=round(y0-cy,2)),pos
if __name__=='__main__':
 fits=[fit(k)[0] for k in range(43,49)]
 save('calibration',fits)
 print(fits)
