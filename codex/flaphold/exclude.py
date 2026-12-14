import csv
from pathlib import Path
prior={q:{'indian_holdout_exclude'}for q in Path('../../indian_holdout/deliver/exclude.txt').read_text().split()}
for k,f,c in [('indian_holdout','deliver/validation','id'),('driftpairs','src/ids','ID'),('drift_holdout','deliver/cohort','id'),('driftisland','src/cohort','id')]:
 for q in csv.DictReader(open(f'../../{k}/{f}.csv')):prior.setdefault(q[c],set()).add(k)
with open('prior.csv','w')as f:
 w=csv.writer(f);w.writerow(['ID','source'])
 for q,v in sorted(prior.items()):w.writerow([q,'+'.join(sorted(v))])
