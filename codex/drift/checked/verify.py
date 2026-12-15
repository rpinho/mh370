import csv,pathlib,hashlib
p=pathlib.Path
for line in p('inputs.sha256').read_text().splitlines():
 h,name=line.split()
 assert hashlib.sha256(p(name).read_bytes()).hexdigest()==h,name
def read(f):
 with open(f) as fd:return list(csv.DictReader(fd))
s=read('summary.csv')
def count(r,d,f):
 return [(int(v['west']),int(v['n30'])) for v in s if v['radius']==str(r) and v['split']==d and v['filter']==f and v['site'] in ('A','W','SE')]
assert count(50,'historical','all')==[(9,36),(11,36),(8,32)]
assert count(50,'later','all')==[(2,13),(5,12),(2,8)]
assert count(50,'any','first')==[(4,13),(11,40),(5,23)]
assert count(50,'any','off_season')==[(5,10),(6,13),(4,8)]
assert count(125,'any','off_season')==[(6,19),(7,19),(8,23)]
ev=read('passes.csv')
assert len({r['ID'] for r in ev})==212
def group(radius,split,seasonal=False):
 return set(r['ID'] for r in ev if r['radius']==str(radius) and r['site'] in ('A','W','SE') and r['split']==split and (not seasonal or (r['inseason']=='1' and r['drogue']=='off' and r['d30']=='1')))
assert not group(50,'historical') & group(50,'later')
assert len(group(50,'later',True))==1 and len(group(125,'later',True))==8
x={(v['ID'],v['site']):v for v in read('examples.csv')}
assert float(x['64052','W']['days_300km'])==522.25
assert float(x['64052','A']['days_300km'])==495.75
assert float(x['300234066023030','SE']['closest_REU_km'])==164.01
print('Verified five data snapshots, 212 buoy IDs, historical and later fractions, overlap and counterexamples.')
