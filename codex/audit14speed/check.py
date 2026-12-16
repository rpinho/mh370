import numpy as np,json,csv,math
from pyproj import Geod
p=dict(np.load('master_posteriors_2d.npz'));g=dict(np.load('grid_2d_coverage_pod.npz'))
def rows(k):return [json.loads(q)for q in open('fits%g.jsonl'%k)]
def before(r):
 h,m,s=map(float,r['t_fmt_utc'][3:-1].split(':'))
 return 3600*h+60*m+s<=18*3600+39*60+58
a=rows(0)
old=None
out=list(csv.DictReader(open('holdout.csv')))
effects=list(csv.DictReader(open('effect.csv')))
lat=p['lat_centers']
def independent(q):
 # Reproduce the immediate branch in the southern band using manually bracketed values.
 # Only use rows within the measured latitude domain of all seven flight levels.
 total=[]
 for l in lat:
  if not -39.30<=l<=-36.45:continue
  u=0.
  for fl in [290,300,320,350,370,390,400]:
   rr=[x for x in q if x['fl_cmd']==fl]
   r=max((x for x in rr if x['lat_arc7']<=l),key=lambda x:x['lat_arc7'])
   t=min((x for x in rr if x['lat_arc7']>l),key=lambda x:x['lat_arc7'])
   z=(l-r['lat_arc7'])/(t['lat_arc7']-r['lat_arc7'])
   def interp(k):return (1-z)*r[k]+z*t[k]
   u+=math.exp(-.5*(interp('bto_chi2')+interp('bfo_chi2')+(interp('fuel_margin_kg')/1000)**2))
  total.append(u)
 return np.array(total)/sum(total)
all_lat=list(csv.DictReader(open('latitude.csv')))
for step in (20,10,5,2.5,1.25):
 if step<20:
  test=rows(step);k=big=cross=0
  for r in test:
   l=r['lat_arc7']
   if l< -40 or l> -25:continue
   rr=[v for v in a if v['fl_cmd']==r['fl_cmd']]
   u=max((v for v in rr if v['lat_arc7']<l),key=lambda v:v['lat_arc7'])
   v=min((v for v in rr if v['lat_arc7']>l),key=lambda v:v['lat_arc7'])
   delta=next(float(t['delta_score'])for t in out if float(t['fl'])==r['fl_cmd'] and float(t['mach'])==r['mach_cmd'])
   k+=1;big+=abs(delta)>20;cross+=abs(delta)>20 and before(u)!=before(v)
  print('Midpoint tests',step,k,big,cross)
  a.extend(test)
 f=np.array([float(r['flight'])for r in all_lat if float(r['step'])==step and r['model']=='1' and -39.30<=float(r['latitude'])<=-36.45])
 np.testing.assert_allclose(independent(a),f/f.sum(),rtol=2e-11)
 q=np.array([float(r['combined'])for r in all_lat if float(r['step'])==step and r['model']=='1'])
 M=np.outer(q,p['r1_prior'].sum(axis=0))*(1-p['pod_eff']);M/=M.sum()
 u,v=np.unravel_index(M.argmax(),M.shape)
 def rank(i,j):return (M>M[i,j]).sum()+1
 if step==20:old=(u,v)
 print(step,u,v,g['cell_lat'][u,v],g['cell_lon'][u,v],M[u,v],rank(*old),M[old],rank(51,7))
print('Distance (km)',Geod(ellps='WGS84').inv(g['cell_lon'][old],g['cell_lat'][old],g['cell_lon'][u,v],g['cell_lat'][u,v])[-1]/1000)
