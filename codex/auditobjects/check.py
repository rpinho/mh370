import json
from pathlib import Path

scores = json.loads(Path('out/summary.json').read_text())
for key, n in [('mix_variance', 14), ('primary', 9), ('mix_literal', 12)]:
    test = scores[key]['main3']['all_variants']
    print(key, test)
    assert (test['n'], test['gt_half']) == (216, n)

import csv
import numpy as np
with open('out/transport_log.csv') as handle:
    runs = list(csv.DictReader(handle))
assert sum(int(r['n']) for r in runs) == 73728
assert sum(int(r['domain_fail']) for r in runs) == 0
with open('out/control_check.csv') as handle:
    assert max(float(r['max_m']) for r in csv.DictReader(handle)) < .12
def rows(folder):
    with open(folder+'/scores_all.csv') as handle:
        return list(csv.DictReader(handle))
actual, reference = rows('out'), rows('reference')
assert len(actual) == len(reference) == 5760
for a, b in zip(actual, reference):
    for col in ('current', 'wind', 'scramble', 'width_km', 'origin', 'leeway', 'variant'):
        assert a[col] == b[col]
np.testing.assert_allclose([float(x['score']) for x in actual],
                           [float(x['score']) for x in reference], atol=1e-10, rtol=0)
