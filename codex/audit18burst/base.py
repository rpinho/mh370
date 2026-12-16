from pathlib import Path
import json,csv,math
import numpy as np
from dataclasses import replace
import trajectory_bto as t
from b777_fuel import DEFAULT_B777,RealAtmosphere2014
atm=RealAtmosphere2014();igrf=t.IGRF2014Declination()
def wr(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
anchor=t.hms_to_sec(0,17,29.416,True)
end=t.BTO_ARC_TIMES_SEC[-1]
from b777_fuel import R_AIR, GAMMA_AIR,G0,H_TROP_M,T_TROP_K,P_TROP_PA,P0_PA,T0_K,LAPSE_K_M
from scipy.ndimage import map_coordinates
from scipy.integrate import cumulative_trapezoid as cum
from scipy.optimize import least_squares
with open('call.csv')as f:bursts=list(csv.DictReader(f))
phone=67195.354+np.array([float(q['t']) for q in bursts])
obs=np.array([float(q['observed'])for q in bursts])
status=np.array([q['status']=='True'for q in bursts])
early=np.array([t.hms_to_sec(18,28,5.904),t.hms_to_sec(18,28,14.904)])
events=np.unique(np.r_[phone,t.BTO_ARC_TIMES_SEC[:-1],t.BFO_CRUISE_TIMES_SEC,early,anchor+np.array([-60,0,60])])
B=t.BTO_ARC_TIMES_SEC[1:6];start=t.RADAR_T_SEC
R=t.R_EARTH_MEAN_KM*1000
def pres(h):
 return np.where(h<=H_TROP_M,P0_PA*(1-LAPSE_K_M*h/T0_K)**(G0/R_AIR/LAPSE_K_M),P_TROP_PA*np.exp(-G0*(h-H_TROP_M)/(R_AIR*T_TROP_K)))
def indices(p,ts):
 i=np.searchsorted(p['ts'],ts);assert np.all(p['ts'][i]==ts);return i
def timing(p,ts):
 return np.array([t.predict_bto_us(p['ts'][i],p['lat'][i],p['lon'][i],p['h'][i]/.3048)for i in indices(p,ts)])
def freq(p,ts):
 return np.array([t.predict_bfo_hz(p['ts'][i],p['lat'][i],p['lon'][i],p['h'][i]/.3048,p['ve'][i],p['vn'][i],p['vz'][i])for i in indices(p,ts)])
def rms(q):return np.mean(np.square(q))**.5
def terminal(p):
 # Terminal displacement sensitivity only. Independent horizontal and height factors, no active engines simulated.
 i=indices(p,anchor);dt=end-anchor
 qs={}
 for r in [.8,1.]:
  la=p['lat'][i]+np.degrees(p['vn'][i]*dt*r/R)
  lo=p['lon'][i]+np.degrees(p['ve'][i]*dt*r/R/np.cos(np.radians(.5*(la+p['lat'][i]))))
  for h in [.5,.95]:
   qs['arc7_'+str(int(100*r))+'_'+str(int(100*h))]=t.predict_bto_us(end,la,lo,h*p['h'][i]/.3048)-t.BTO_ARC_OBS_US[-1]
 return qs
lb=.45359237
F=73908*lb
Z=174369.
K=1852/3600
L=np.log1p(F/Z)
table=np.genfromtxt('range.csv',delimiter=',',skip_header=1)
assert table.shape==(22,6)
from scipy.interpolate import PchipInterpolator
curves={}
for lvl in np.unique(table[:,0]):
 subset=table[table[:,0]==lvl]
 s=subset[np.argsort(subset[:,1])]
 x=s[:,1];freqs=1/s[:,4]
 curves[lvl]=(x,freqs,PchipInterpolator(x,freqs),PchipInterpolator(x,x/s[:,5]))
 assert np.allclose(curves[lvl][2](x),freqs)
def gridrates(fl,kt):
 rate=np.zeros((4,len(fl)));off=0.;count=0.
 for lvl,(x,y,pc,pd) in curves.items():
  w=np.interp(fl,list(curves),[float(q==lvl)for q in curves])
  if w.max()<=1.e-10:continue
  v=kt.clip(x[0],x[-1]);out=(kt>x[-1])|(kt<x[0])
  j=np.searchsorted(x,kt).clip(1,len(x)-1)
  linear=y[j-1]+(y[j]-y[j-1])*(kt-x[j-1])/(x[j]-x[j-1])
  rate+=w*np.array([pc(kt),linear,pd(kt),pc(v)])
  off+=w*out;count+=w
 assert np.max(abs(count-1))<1.e-8 and rate.min()>0
 return rate,off
