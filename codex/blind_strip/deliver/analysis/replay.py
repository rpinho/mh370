"""Offline replay from station-level public display samples and local depth crops."""
import sys
from supplemental import *
def replay():
 for item in Path('lock.txt').read_text().splitlines():
  key,name=item.split()
  assert digest(Path(name).read_bytes())==key,name
 expected=json.loads(Path('expected.json').read_text())
 for name,key in expected['inputs'].items():
  assert digest(Path(name).read_bytes())==key,name
 with np.load(data/'samples.npz') as z:
  assert len(z)==75
  for m in z.values():
   assert m.shape==(80,3392) and m.min()>=0 and m.max()<=255
 # Check the map position of the line labels against the archived color mask.
 x,y,sizes=np.load(data/'purple.npy').T
 mask=np.zeros((976,1381),bool);mask[y,x]=1
 cc,n=nd.label(mask,np.ones((3,3)))
 counts=np.bincount(cc.ravel());assert np.all(counts[cc[y,x]]==sizes)
 yx=np.array(nd.center_of_mass(mask,cc,np.flatnonzero(counts[1:]>=35)+1))
 for r in labels:
  assert np.linalg.norm(yx-[float(r['v']),float(r['u'])],axis=1).min()<.15
 assert abs((q-origin)@v).max()<21
 dump(True);fit()
 old=json.loads(Path('original.json').read_text())
 new=json.loads(Path('frozen.json').read_text())
 for key in old:np.testing.assert_allclose(old[key],new[key],atol=1e-8,rtol=1e-8)
 dump(False);evaluate(True);evaluate(False);compare()
 for name,key in expected['results'].items():
  assert digest(Path(name).read_bytes().replace(b'\r\n',b'\n'))==key,name
 if '--figures' in sys.argv:
  from draw import draw
  draw()
 print('Verified source samples, centroid components, frozen model, block separation and',len(expected['results']),'rounded summaries.')
if __name__=='__main__':replay()
