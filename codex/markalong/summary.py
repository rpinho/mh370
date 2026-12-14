import csv
rows=list(csv.DictReader(open('effects.csv')))
unc=list(csv.DictReader(open('uncertainty.csv')))
key=lambda r:tuple(r[k] for k in ['design','sign','drift','mask'])
U={(*key(r),r['comparison'],r['region']):r for r in unc}
def keep(r):return r['mix']==r['rat']=='0.25'
fmt=lambda x:round(100*float(x),3)
def ts(r):return [fmt(r[k]) for k in ['south','north','gap']]+[r['i']+'-'+r['j'],fmt(r['top']),fmt(r['tv_vs_across']),fmt(r['across50'])]
for r in rows:
 if keep(r) and r['sign']=='both' and r['design'] in ['paired','local','crossed','upstream'] and r['model']!='shuffle0':
  print(*key(r),r['model'],*ts(r))
print('primary, gaps in percentage points, by bootstrap and shuffle')
for r in unc:
 if r['region']=='north_minus_south' and r['comparison']=='joint_minus_across' and (r['sign']=='both' or (r['mask']=='strip' and r['drift']=='all')):
  v=U[(*key(r),'joint_minus_shuffle',r['region'])]
  print(*key(r),*[fmt(r[k]) for k in ['estimate','low','high']],*[fmt(v[k]) for k in ['estimate','low','high']])
print('site settings all + strip')
for r in rows:
 if keep(r) and r['mask']=='strip' and r['drift']=='all' and r['model']=='joint' and (r['sign']=='both' or r['design']=='paired'):
  print(*key(r),*ts(r))
