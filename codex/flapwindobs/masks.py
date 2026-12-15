from pathlib import Path
import numpy as np
lines=[]
for p in sorted(Path('.').glob('*.npz')):
 with np.load(p)as a:
  pairs=0
  for k in a:
   if k.endswith('_u') or k in ('u','u_obs'):
    other=k[:-1]+'v'if k.endswith('u')else 'v_obs'
    assert np.array_equal(np.isnan(a[k]),np.isnan(a[other])),(p,k)
    assert np.array_equal(np.isfinite(a[k]),np.isfinite(a[other]))
    assert not np.isinf(a[k]).any() and not np.isinf(a[other]).any()
    pairs+=1
  assert pairs==(3 if p.name.startswith('windsat') else 12),(p,pairs)
  lines.append(f'{p.name} {pairs} vector pairs checked for identical masks and no infinite values')
assert len(lines)==5
Path('masks.txt').write_text('\n'.join(lines)+'\n')
