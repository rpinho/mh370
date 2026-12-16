import score as s
from pathlib import Path
import numpy as np, tempfile
from scipy.ndimage import gaussian_filter as smooth
def main():
 rng=np.random.default_rng(44102)
 with tempfile.TemporaryDirectory(dir='.') as folder:
  path=Path(folder)/'control.npy'
  for dy,dx in [(0,0),(4,-7),(-8,5),(9,12)]:
   a=115+smooth(rng.normal(0,22,(441,441)),2)+rng.normal(0,2,(441,441))
   a[218:223,218:223]+=90
   b=np.roll(a,(dy,dx),(0,1))+rng.normal(0,1,a.shape)
   a[:,:145]=-1;b[380:]=-1
   np.save(path,np.stack([a,b]))
   r=s.run(path)
   assert r['repeat'] and r['east_m']==dx*5 and r['north_m']==-dy*5,r
   print('Injected echo recovered, east/north metres',r['east_m'],r['north_m'])
  for second in [rng.normal(115,8,a.shape),np.full(a.shape,-1.)]:
   np.save(path,np.stack([a,second]))
   assert not s.run(path)['repeat']
   print('No match on negative control')
if __name__=='__main__':main()
