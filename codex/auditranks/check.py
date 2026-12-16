"""Replay from the independent draws and the recorded transition diagnostics."""
import json
from pathlib import Path
import numpy as np

def read(name):
    return json.loads(Path(name + '.json').read_text())

base = read('s1_baseline')['Model_C']['regions']
assert base[0]['posterior_mass'] == .17212 and base[0]['area_km2'] == 2396.2
d = np.load('s2_draws.npz')
assert len(d['eps']) == 2000
leaders = []
for method, expected in [('interp', 828), ('exact', 840)]:
    fixed = d[method + '_fixed'].round(5)
    assert (fixed.argmax(axis=1) == 0).sum() == 2000
    lead = d[method + '_ov'][:, 0, 0] > 0
    leaders.append(lead)
    jac = d[method + '_jac'].diagonal(axis1=1, axis2=2) >= .5
    assert lead.sum() == expected and jac[:, :3].all(axis=1).sum() == 95
    disk = d[method + '_diskC']
    wins = (disk[:, 0] > disk[:, 1]).sum(axis=0)
    assert (wins[0], wins[-1]) == (1644, 986)
    print(method, 'fixed 2000, overlapping', lead.sum(), 'Jaccard >= .5', jac[:,0].sum(),
          'all ten', jac.all(axis=1).sum(), 'disk wins 100..3000 km²', wins)
assert (leaders[0] != leaders[1]).sum() == 12
flip, = read('s4_sweep')['transitions']
diag = read('s5_diag')['a_transition']
assert (flip['from'], flip['to']) == ('N','S')
for key in ['eps_lo','eps_hi']:
    assert round(flip[key],6) == .217453 and diag[key] == flip[key]
assert len(diag['cells_entering']) == len(diag['cells_leaving']) == 1
assert diag['TV_posterior_lo_hi'] < 1e-12
print(flip, 'bridge', diag['cells_entering'], diag['bridge_tests'])
