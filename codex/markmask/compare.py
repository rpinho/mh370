from route import *
from analytic import extremum
def shared():
 data=list(csv.DictReader(open('hidden.csv')))
 for k in ['J','D','N','phase1','phase2','D0','D1','sc1','sc2','sc3','sc4']:
  rows=[r for r in data if r['period']==k and r['include']=='core']
  der=np.array([float(r['added_m'])for r in rows])
  speeds=np.array([[float(r[name])for name in ['first_kn','last_kn']]for r in rows])
  print('post-hoc',k,'max implied , peak mean , count over 10/12kt , peak excess km',round(speeds.max(),3),round(speeds.mean(axis=1).max(),3),int((speeds.mean(axis=1)>10).sum()),int((speeds.mean(axis=1)>12).sum()),round(der.max()/1000,3))
 for i in [497,562]:
  print('witness',i,'speed',ell(J[i],J[i+1]),'required excess km',(10-ell(J[i],J[i+1]))*1.852)
 # Given half-hour endpoints discarded, the observed 2-leg total bounds detour. Each maritime event requires d from interpolant,
 # another necessary lower bound on midpoint deviation via maximum movement in either direction from a stationary event.
 print('analytic necessary threshold at capped speeds')
 for v in [10.8,11,12,13,14,15]:
  # cap test any stationary 20-min waits
  W=dist[:-1];E=dist[1:]
  # Discard midpoint information entirely via huge uncertainty.
  x,y,z=extremum(W,E,C,v,1/3,1e5)
  spare=-np.inf
  for lag in range(32,67):
   slack=np.minimum(65-x[:-lag,:,None]-x[lag:,None,:],lag-y[:-lag,:,None]-z[lag:,None,:])-33-T/U
   spare=max(spare,slack.max())
  print(v,'kt continuous necessary total spare minutes',round(spare*60,4))
if __name__=='__main__':shared()
