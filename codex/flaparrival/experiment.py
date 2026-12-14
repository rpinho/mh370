import csv,numpy as np
from pathlib import Path
def vec(angle):return np.exp(1j*np.radians(angle))
def predict(direction,speed):
 wave=speed*vec(direction)
 return dict(extra20=wave+.10*vec(20),extra10=wave+.10*vec(10),wave16=(speed+.1)*vec(direction+16),wave20=(speed+.1)*vec(direction+20),wind16=(speed+.1)*vec(16))
r=np.random.default_rng(6180)
for _ in range(4096):
 d,v=r.uniform(-160,160),r.uniform(.01,.5)
 a=predict(d,v)
 assert abs(abs(a['extra20']-v*vec(d))-.1)<1e-12
 assert abs(abs(a['wave16'])-v-.10)<1e-12
 assert abs(np.angle(a['wave16']/vec(d),deg=True)-16)<1e-10
 assert abs(np.angle(a['wind16'],deg=True)-16)<1e-10
 assert abs(predict(0,v)['wave16']-predict(0,v)['wind16'])<1e-12
rows=[]
for x in csv.DictReader(open('../../flapfieldtrial/src/metrics.csv')):
 d=float(x['undrogued_left_relative_wind_arrow_deg']);f=float(x['genuine_rel_drogued_m_s'])*vec(float(x['left_relative_wind_arrow_deg']))
 v=float(x['undrogued_rel_drogued_m_s'])
 assert abs(np.angle(f/vec(d),deg=True)-float(x['left_relative_undrogued_deg']))<2e-5
 for lab,y in predict(d,v).items():
  rows.append([x['frames'],x['baseline'],x['fit'],lab,abs(y-f)*100,(abs(y)-abs(f))*100,np.angle(y/f,deg=True)])
with open('experiment.csv','w')as h:
 w=csv.writer(h,lineterminator='\n');w.writerow('frames reference fit rule vector_error_cm_s speed_error_cm_s angle_error_left_deg'.split());w.writerows(rows)
