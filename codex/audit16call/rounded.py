from model import *
import csv
bursts=list(csv.DictReader(open('data/call1_rx_bursts.csv')))
t=np.array([float(r['t_sec']) for r in bursts])-start
obs=np.array([float(r['bfo_hz']) for r in bursts])
status=np.array(['Status Report' in r['su_type'] for r in bursts])
def metrics(y):
 z=y-obs
 steps,inv=np.unique(t,return_inverse=True)
 m=np.bincount(inv,weights=z)/np.bincount(inv)
 return [rms(z),rms(z-z.mean()),rms(z[status]),rms(m),np.sqrt(np.trapezoid(m*m,steps)/61),max(abs(y-base))]
base=evaluate(t,'steady',[0])
rows=[]
for case,coeff in [('steady',[0]),('symmetric25',[0]),('symmetric25',[200,0,-300]),('symmetric25',[-200,0,300])]:
 y=evaluate(t,case,coeff)
 print(case,coeff,np.round(metrics(y),4))
 if coeff[0]==200:
  main=y
  with open('burst_comparison.csv','w') as f:
   w=csv.writer(f);w.writerow('t observed status steady level_turn rounded_turn'.split())
   w.writerows(zip(t,obs,status,base,evaluate(t,case,[0]),y))
# Vary alignment of the speed profile with the turn, or shift the turn independently.
for bank_offset in [-5,-2,0,2,5]:
 for speed_offset in [-5,-2,0,2,5]:
  x=Polynomial([-speed_offset/30.5,1.])
  coeff=(200-300*x*x).coef
  track,rate=cases['symmetric25']
  y=evaluate(t,(track-bank_offset*rate,rate),coeff)
  rows.append([bank_offset,speed_offset,*metrics(y)])
with open('shifts.csv','w') as f:
 w=csv.writer(f);w.writerow('turn_delay_s vertical_delay_s rms shape status equal_epochs time_weighted max_model_gap'.split());w.writerows(rows)
for col in range(2,8):print(col,np.round(np.min(np.array(rows)[:,col]),4),np.round(np.max(np.array(rows)[:,col]),4))
# Whole family of round-number scale and curvature variants. No selection on errors.
with open('amplitudes.csv','w') as f:
 w=csv.writer(f);w.writerow('apex curvature rms shape status equal_epochs time_weighted max_model_gap'.split())
 grid=[]
 for apex in range(150,251,25):
  for curvature in range(250,351,25):
   vals=metrics(evaluate(t,'symmetric25',[apex,0,-curvature]))
   w.writerow([apex,curvature,*vals]);grid.append(vals[0])
print('grid',np.round([min(grid),np.median(grid),max(grid)],3))
