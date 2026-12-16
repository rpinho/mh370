import csv,json
def data(name):return list(csv.DictReader(open(name+'.csv')))
d=data('direct')
hub=json.load(open('study8.json'))
assert len(d)==220
source=hub['sweep_results']
assert source[18]==source[36]
for x in d[:55]:
 assert abs(float(x['margin_change']))<.1
 assert abs(float(x['bto'])-source[int(x['row'])]['bto_rms_us'])<1
assert [sum(int(x['strict']) for x in d if x['case']==n) for n in ('hub','table3','table3free','earlier')]==[6,2,3,3]
assert not set(x['row'] for x in d if x['case']=='hub' and int(x['strict'])) & set(x['row'] for x in d if x['case']!='hub' and int(x['strict']))
assert len(data('stock'))==910 and len(data('performance'))==66
assert max(abs(float(x[k]))for x in data('fuel_checks') for k in ('polar500','forward_error','curve'))<.2
assert all(x['same']=='True'for x in data('linkcheck'))
assert all(x['agreement']=='True'for x in data('checks'))
print('Cross-checks passed')
