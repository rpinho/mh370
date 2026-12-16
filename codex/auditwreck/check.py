import csv
def read(f):return list(csv.DictReader(open(f+'.csv')))
p={r['id']:r['site']for r in read('key')}
assert len(p)==10 and set(p)==set(r['id']for r in read('masked'))
for r in read('masked'):
 print(p[r['id']],r['aligned'],r['repeat'])
 assert r['aligned']==r['repeat']=='False'
r=read('paired')
assert len(r)==24 and [a['ga'] for a in r if a['aligned']=='True']==['1029'] and all(a['same_recovered']=='True' for a in r)
print('paired summaries',len(r),'same-layer software checks',sum(a['same_recovered']=='True'for a in r))
