import numpy as np,csv
from pyproj import Transformer
T=Transformer.from_crs(4979,4978,always_xy=True)
norm=lambda z:np.linalg.norm(z,axis=-1)
def shift(s,v,p,f):
 return -(v*(s-p)).sum(axis=-1)/norm(s-p)*f/299792458
def finite(s,v,p,f):
 return -(norm(s+v*.2-p)-norm(s-v*.2-p))*f/299792458/.4
def controls():
 rng=np.random.default_rng(611);n=4096;s=rng.uniform(1e7,3e7,(n,3));v=rng.uniform(-75,75,(n,3));p=rng.uniform(-6e6,6e6,(n,3))
 for f in (1646652500.,3615152500.):
  known=finite(s,v,p,f)
  d=shift(s,v,p,f)
  assert np.max(abs(d-known))<.00001 and np.min(abs(d-np.roll(known,29)))>.00001
  planted=rng.uniform(120.,180.,n);obs=known+planted
  assert np.max(abs(obs-d-planted))<.00001
  assert np.min(abs(obs-d-np.roll(planted,10)))>.00001
 print('Doppler controls',n)
def run():
 controls()
 r=list(csv.DictReader(open('r.csv')))
 assert len(r)==13 and [int(x['bto'])for x in r[:6]]==[14920,14860,14860,14920,14940,14920]
 key=lambda x:(x['channel'],x['unit'],x['baud'])
 selected=[x for x in r[:6] if key(x)==key(r[6])]
 assert selected==r[4:6] and {key(x)for x in r[4:11]}=={('36ED','4','1200')} and all(key(x)!=key(r[6])for x in r[11:])
 assert [int(x['bfo'])for x in r[6:]]==[111,141,168,204,252,182,-2]
 s=np.array([18122900.,38080000.,828500.]);v=np.array([2.16,-1.07,63.90]);g=np.array([-2368800.,4881100.,-3342000.])
 for name,p in [('table2',np.array([-1293000.,6238300.,303500.])),('table5',np.array(T.transform(101.71,2.75,0.))),('table9',np.array(T.transform(101.7,2.7,0.)))]:
  up=shift(s,v,p,1646652500.);down=shift(s,v,g,3615152500.)
  assert abs(up-finite(s,v,p,1646652500.))<1e-5 and abs(down-finite(s,v,g,3615152500.))<1e-5
  assert round(up)==-6 and round(down)==-85
  print(name,'uplink downlink predicted required bias',np.round([up,down,179+up+down,88-29-up-down],5))
 y=np.array([float(x['bfo'])for x in selected]);assert y.mean()==88
 nominal=150-6-85+29
 assert nominal==88
 for b in [0,-1.5,-2]:
  err=nominal+b-y
  print('change',b,'individual',err,'mean',err.mean(),'rms',np.sqrt((err**2).mean()))
 assert np.ptp(y)==2
 # Largest absolute movement from rounding the three published integer contributions to nearest Hz.
 print('three simultaneous rounding errors',min(i+j+k for i in [-.5,.5]for j in [-.5,.5]for k in [-.5,.5]),1.5)
if __name__=='__main__':run()
