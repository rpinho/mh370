from geo import *
r=list(csv.DictReader(open('results.csv')))
s=list(csv.DictReader(open('stops.csv')))
def total(rows,n):return sum(int(a[n])for a in rows)
out=[]
for name in sorted({g['scenario']for g in r}):
 a=[q for q in r if q['scenario']==name]
 b=[q for q in s if q['scenario']==name]
 assert len(a)==len(b)==9
 d=dict(scenario=name)
 for k in ['hit50','daily','interp_extra','hit25','hit75','day240','day300','low1','high1','low5','high5','ambiguous1m','dry_nohit','exit_nohit','terminal_extra']:
  d[k]=total(a,k)
 for k in ['inside_first','by_d270_only','early_stopped_hit','phase1','phase2','phase3']:d[k]=total(b,k)
 for quantity in ['hit50','hit25','hit75','day240','day300','low5','high5']:
  top=max(int(q[quantity])for q in a)
  d['best_'+quantity]=' '.join(q['group']for q in a if int(q[quantity])==top)
 out.append(d)
save('audit',out)
print('totals',sum(total(r,k) for k in ['hit50']),sum(int(z['positions'])for z in csv.DictReader(open('referee.csv'))))
for g in r:
 if int(g['ambiguous1m']):print('ambiguous',g['scenario'],g['group'])
