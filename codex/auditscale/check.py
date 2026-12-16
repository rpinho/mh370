"""Replay the referee's comparisons from unlocated rank pairs and stratum totals."""
import json
from pathlib import Path
import numpy as np

d = np.load('comparisons.npz')
for code, kept in [('B',1259),('C',1413)]:
    ranks = d[code]
    assert np.array_equal(np.sort(ranks), np.arange(len(ranks)))
    n = int(np.ceil(.01*len(ranks)))
    observed = int((ranks[:n] < n).sum())
    print(code, observed, n, observed/n)
    assert (observed,n) == (kept,1534)
for key, n, moved in [('native',115861,19208),('step200',113142,14664),('double',113142,18475)]:
    table = d[key]
    assert table.sum() == n and n - table.trace() == moved
    print(key, moved, n, moved/n)
cal = json.loads(Path('calibration.json').read_text())
shifts = np.load('shift_ds_full.npy') <= cal['obs_rem_B_ds']
assert shifts.shape == (101,70) and shifts.sum() == 527 and shifts[50].sum() == 13
print('shifts', shifts.sum(), shifts.size, 'zero latitude displacement', shifts[50].sum(), 70)
for key, count in [('first',41152),('second',130829)]:
    masses, joint = d[key].T
    surv = joint/np.maximum(masses,1e-12)
    assert abs(joint.sum()-d[key+'_mass']) < 1e-12
    for selector in [np.ones(28,dtype=bool), masses>0, masses>.001]:
        m, s = masses[selector], surv[selector]
        obs = d[key+'_mass'] if selector.sum() == 28 else (m*s).sum()
        rng = np.random.default_rng(1)
        hits = 0
        for _ in range(40):
            perm = np.argsort(rng.random((10000,len(m))),axis=1)
            hits += int(((m*s[perm]).sum(axis=1) <= obs).sum())
        print(key,len(m),'strips',hits,'/ 400000')
        if len(m) == 28: assert hits == count
gen = cal['recovery_exact']['prior*S_C (published generator)']
for regime in ['steep(p90>15)','all valid ±40NM']:
    v = gen[regime]
    print(regime,v['top20_B'],v['top20_C'])
    assert (v['top20_C']>v['top20_B']) == regime.startswith('steep')
