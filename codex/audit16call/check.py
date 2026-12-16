import csv,numpy as np
def rows(name):return list(csv.DictReader(open(name+'.csv')))
def column(name,key):return np.array([float(x[key]) for x in rows(name)])
assert len(rows('scores'))==36 and len(rows('variable'))==6
assert len(rows('shifts'))==25 and len(rows('amplitudes'))==25
assert np.allclose(column('baseline','rms'),[1.241,12.841,6.841,1.702,6.670,60.191],atol=.001)
assert np.allclose(column('variable','rms'),[1.2411,1.2358,1.2672,1.2412,1.2375,1.2283],atol=.00015)
a=column('burst_comparison','observed')
for name,b in zip(['steady','level_turn','rounded_turn'],[1.2406,1.7019,1.2638]):
 assert abs(np.sqrt(np.mean((column('burst_comparison',name)-a)**2))-b)<.0001
assert max(abs(column('burst_comparison','steady')-column('burst_comparison','rounded_turn')))<.209
assert len(np.unique(column('burst_comparison','t')))==50
print('Baseline, forward propagation, sensitivity and 51-row checks passed.')
