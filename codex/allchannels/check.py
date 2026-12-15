import csv
a=list(csv.DictReader(open('common.csv')))
assert len(a)==153 and all(r['lb']=='2' and r['ub']=='1'for r in a)
assert all(r['low']==r['no_final_low'] and r['high']==r['no_final_high']for r in a)
assert sum(int(r['minus_two'])for r in a)==62
assert all(float(r['low'])<=-1.5<=float(r['high']) for r in a if r['model']=='timings')
assert max(float(r['low'])for r in a)>min(float(r['high'])for r in a)
