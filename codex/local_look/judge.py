from axes import *
import csv
data=list(csv.DictReader(open('fit.csv')))
assert len([r for r in data if r['hugin']=='1'])==40
assert len(data)==220 and len({r["site"] for r in data})==44
def good(r):
 if int(r["n"])<36:return False
 a,b,c=[float(r[k]) for k in ['narrow','broad','fit']]
 return max(abs(delta(a,b)),abs(delta(b,c)),abs(delta(a,c)))<=10
def passes(r):
 return good(r) and max(abs(delta(float(r[k]),float(r['heading'])))for k in ['narrow','broad','fit'])<=10
for k in [5,10,15,20,30]:
 for h in [1,0]:
  sub=[r for r in data if r['heading'] and int(r['hugin'])==h and int(r['km'])==k]
  print(k,h,len(sub),sum(int(t['n'])>35 for t in sub),sum(passes(t) for t in sub),sum(abs(delta(50,float(t['heading'])))<=10 for t in sub))
  if h:assert sum(passes(t)for t in sub)<6
print('first non-empty distance with method agreement',min(int(t['km'])for t in data if t['site']=='13102'and good(t)))
