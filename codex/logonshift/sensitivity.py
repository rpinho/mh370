from check import *
from scipy.interpolate import PchipInterpolator
# Relative to first bit, historical 6 decay 0 to 6 Hz during 7.04 s. Fit linear initial and decay from ACK.
rt=np.log(61/hshift[2])/hist[2]
assert 53<1/rt<55
initial=y[:,0]*np.expm1(-rt*t[0])
assert min(initial)>6
print('template back-extrapolation excess at first',np.round([initial.min(),initial.max()],2))
print('monotone first correction would require measured change Hz',np.round([min(y[:,0]-z[:,0]),max(y[:,0]-z[:,0])],2))
alt=slice(-2,None)
lookup={(r['w'],r['kind'],r['sm']):r for r in rows}
adj=y.copy()
for j,r in enumerate(rs):
 q=lookup[r['w'],r['kind'],r['sm']]
 adj[j,alt]=[-float(q['freq1']),-float(q['freq2'])]
vel=np.array([r['k'] for r in rs])
print('alternate 18:28 AFC, adjusted template & independent fit successes',sum(mask(template-adj)),sum(mask(pred-adj)))
for v in [y,adj]:
 for l in (3,5,7,10):
  print('width',l,'historical exp,fit,any',sum(abs(template-v).max(1)<=l),sum(abs(pred-v).max(1)<=l),sum(bounds(v,x,l)[0]))
# Model visible sampling gap in historical sequence.
for gap in [-3,0,3]:
 hist1=hist.copy();hist1[2]+=gap
 p=PchipInterpolator(hist1,np.maximum(hshift,0))(x)
 print('shape-preserving cubic sensitivity, shift second early marker s, predicted percentages at 18:27 and 18:28, hits',gap,np.round(100*p[[1,4]]/61,3),sum(mask(p*y[:,:1]/61-y)))
# measured historical sequence residuals conditional on a 61 Hz settled value
print('historical scaled exp vs historical offsets Hz',np.round(61*np.exp(-rt*hist)-hshift,3))
# marker location and terminal-value uncertainty, illustrative +/-2 pixel box
xx=(270+rng.uniform(-2,2,n)-184-rng.uniform(-2,2,n))*240/930
hh=(253+rng.uniform(-2,2,n)-159)*140/642
settle=rng.uniform(59,63,n)
tt=-xx/np.log(1-hh/settle)
e=np.exp(-x[None,None,:]/tt[:,None,None])*y[:,0][None,:,None]
counts=mask(e-y[None,:,:]).sum(1)
print('4096 template perturbations tau 0 10 50 90 100pct',np.round(np.percentile(tt,[0,10,50,90,100]),2))
print('hits',np.percentile(counts,[0,10,50,90,100]))
# A monotonic-preserving profile with slow lead-in from log-on and the registered exponential afterwards
times=np.linspace(t[0],170,500)
for delta in [0,3,6]:
 vals=np.where(times<0,y[:,0,None]+delta*times/t[0],y[:,0,None]*np.exp(-rt*times))
 assert (np.diff(vals,axis=1)<=1e-8).all()
 assert abs(vals[:,0]-z[:,0]).min()>90
with open('routes.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['case_row','model','course','mid_extra','field','speed','turn_law','ack_hz','tau_sec','extrapolated_hz_max','historical_template_hz_max','alternate_hz_max','any_exp_7Hz','tau_min','tau_max'])
 for i,r in enumerate(rs):
  w.writerow([i+2,*[r[k] for k in ['k','bearing','dv','w','kind','sm']],*[round(float(v),5) for v in (y[i,0],tau[i],abs(err[i]).max(),abs(template[i]-y[i]).max(),abs(template[i]-adj[i]).max(),ok[i],1/M[i],1/m[i])]])
for row in csv.DictReader(open('routes.csv')):
 assert float(row['tau_max'])>=float(row['tau_min'])>0
assert sum(1 for _ in csv.DictReader(open('routes.csv')))==71
