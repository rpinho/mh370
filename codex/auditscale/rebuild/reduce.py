"""Export unlocated rank comparisons, slope tables and strip sums. No survey masks."""
from pathlib import Path
import os, sys
import numpy as np

root = Path(sys.argv[1])
dest = Path(sys.argv[2])
os.environ.setdefault("MODEL", str(root/"model"))
model = (Path(__file__).parent/'05_models.py').read_text()
# Use exactly the referee's model and support definitions.
exec(model.split('R={"support":{}}')[0].replace('W="."', 'W=str(root)'))
support, _, strict = sets.values()
updated = run(sub(N["p90_n3"],support,b["slope_p90"]),sub(N["tri_n3"],support,b["tri"]))
result = {}
for code, alt in zip('BC',updated):
    # Rows index baseline density rank, values are ranks on the replacement.
    # Keep only positive-density cells inside the published corridor.
    old, new = [r.posterior[c40]/area[c40] for r in (base[code],alt)]
    assert np.array_equal(old>0,new>0)
    o = np.argsort(-old[old>0],kind='stable')
    rank = np.argsort(np.argsort(-new[new>0],kind='stable'),kind='stable')
    result[code] = rank[o].astype('int32')
for name, region, src, dst in [
    ('native', support, b['slope_p90'], N['p90_n3']),
    ('step200',strict,N['p90_raw1'],N['p90_raw200']),
    ('double',strict,N['p90_raw1'],N['p90_raw2'])]:
    mask=region & c40
    result[name]=np.bincount(3*cls(src[mask])+cls(dst[mask]),minlength=9).reshape(3,3)
for name, density in [('first',prior), ('second',np.load(root/'out/prior2.npy'))]:
    joint=density*b['survB']
    result[name]=np.array([(p.sum(),m.sum()) for p,m in zip(np.split(density,28),np.split(joint,28))])
    result[name+'_mass']=joint.sum()
np.savez_compressed(dest/'comparisons.npz',**result)
