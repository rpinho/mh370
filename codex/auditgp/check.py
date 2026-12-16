"""Audit published counts from CSV alone, standard library only."""
from collections import Counter, defaultdict
import csv,math,statistics
def read(k):
 with open(k+'.csv',newline='') as f:return list(csv.DictReader(f))
def flag(r,k='hit'):return r[k]=='True'
P=[r for r in read('pairs') if not flag(r,'example')]
assert len(P)==20 and len(set(r['gp'] for r in P))==17 and Counter(r['layer'] for r in P)=={'DT':9,'AUV':11}
assert not any(flag(r,k) for r in P for k in ['aligned','rotated_aligned','partner_high','repeat'])
assert {r['gp'] for r in P if int(r['partner_controls'])<20}=={r['gp'] for r in P if r['train_r']=='nan'}=={'13','17'}
assert len(read('injected'))==18 and all(flag(r,'aligned') and r['east_m']=='35' and r['north_m']=='20' for r in read('injected'))
for r in read('pairs'):
 for u in [x for x in read('alignment') if x['gp']==r['gp'] and x['layer']==r['layer'] and x['mode']=='signed' and x['rotated']=='False']:
  assert (r['train_r'],r['check_r'],r['aligned'])==(u['train'],u['check'],u['ok'])
assert [(r['gp'],r['mode'],r['rotated']) for r in read('alignment') if flag(r,'ok')]==[('10','amplitude','False'),('12','amplitude','False')]
for k,v in [('sector_peak',4),('disk_peak',6)]:
 assert [r['bearing'] for r in sorted(read('gp046'),key=lambda r:-float(r[k]))].index('135')+1==v
C={r['gp']:r for r in read('contact-audit') if not flag(r,'check')}
R={r['gp'] for r in read('repeat') if r['kind']=='repeat'}
assert len(C)==43 and len(R)==7 and not any(flag(C[g],'rank_hit') for g in R)
S=read('sensitivity')
assert len(S)==2430
for r in S:
 if r['sign']=='bright' and r['radius']=='40' and r['dx']==r['dy']=='0' and r['gp'] in C:
  assert r['tail']==C[r['gp']]['tail']
assert all(flag(r,'usable') for r in S if r['gp'] in R)
assert Counter((r['gp'],r['radius'],r['sign']) for r in S if r['gp'] in R and flag(r))=={('20','75','dark'):9,('20','120','dark'):9,('9','120','dark'):3}
N=read('native')
def sel(rows,k='10',s='bright'):
 return [r for r in rows if r['radius']==k and r['sign']==s]
def joint(rows,key):
 d=defaultdict(list)
 for r in rows:d[r[key]].append(r)
 paired={i:v for i,v in d.items() if len(v)==2 and all(flag(r,'usable') for r in v)}
 return len(paired),sorted(i for i,v in paired.items() if all(flag(r) for r in v))
first={}
for g,r in C.items():first.setdefault(r['group'],g)
single={r['gp'] for r in read('pixel') if r['sign']=='bright' and flag(r)}
def summarize(label,v):
 print(label,len(v),'hits',[r['gp'] for r in v if flag(r)],'east',sum(float(r['east'])>0 for r in v),'ref. hits/east/total',*[sum(int(r[k]) for r in v) for k in ('reference_hits','reference_east','controls')])
A=[r for r in sel(N) if r['gp'] in C and r['layer']=='GP']
assert len(A)==43 and all(flag(r,'usable') for r in A)
assert [r['gp'] for r in A if flag(r)]==['2','6','17','18','34','46','47']
summarize('all',A)
summarize('lowest id per line',[r for r in A if r['gp'] in first.values()])
summarize('exclude previous single-cell 40 m hits',[r for r in A if r['gp'] not in single])
summarize('repeat cases',[r for r in A if r['gp'] in R])
assert not any(flag(r,'ok') for r in read('ga_alignment'))
for k in ['10','40']:
 for s in ['bright','dark','absolute']:
  p=[r for r in sel(N,k,s) if r['gp'] in C and r['layer']!='GP']
  a={r['gp']:r for r in sel(N,k,s) if r['layer']=='GP'}
  assert len(p)==20 and not any(flag(r) and flag(a[r['gp']]) for r in p)
  t=sel(read('transfer_native'),k,s)
  print(k,s,'GP pairs evaluable',sum(flag(r,'usable') for r in p),'GA',joint(sel(read('ga_native'),k,s),'ga'),'museum',joint([r for r in t if r['marker']=='WAM'],'ga'))
  assert joint([r for r in t if r['marker']=='GA'],'ga')==(18,[])
print('Checks passed.')
