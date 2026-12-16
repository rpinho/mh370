import csv,statistics
from pathlib import Path
def records(name):
 with open(name,newline='')as f:
  return [{k:float(v) for k,v in q.items()}for q in csv.DictReader(f)]
report=[]
for name in ['grid','grid_trim','forward','forward_trim']:
 data=records(name+'.csv')
 for page in sorted(set(r['page'] for r in data)):
  a=[r for r in data if r['page']==page]
  best=[];dec=[]
  for side in sorted(set(r['left']for r in a)):
   t=[r for r in a if r['left']==side]
   def peak(g):return max(g,key=lambda r:abs(r['score']))
   b=peak(r for r in t if r['map']==page and not r['simulated'])
   d=peak(r for r in t if r['map']!=page)
   s=peak(r for r in t if r['simulated'])
   assert (s['dx'],s['dy'])==(17,-11)
   best.append(b);dec.append(d)
  x,y=best
  ok=all(abs(x[k]-y[k])<=lim for k,lim in [('dx',8),('dy',8),('pitch',.101),('bearing',3)]) and x['score']*y['score']>0 and all(abs(b['score'])>abs(d['score'])for b,d in zip(best,dec))
  report.append([name,int(page),int(ok),*[r[k]for r,d in zip(best,dec)for k in ['dx','dy','score','bearing','pitch']],*[abs(d['score'])for d in dec]])
  print(name,int(page),ok)
assert sum(q[2] for q in report)==1 and report[1][2]
with open('summary.csv','w')as f:
 w=csv.writer(f);w.writerow('test page agree port_dx port_dy port_score port_bearing port_pitch stbd_dx stbd_dy stbd_score stbd_bearing stbd_pitch port_swap stbd_swap'.split());w.writerows(report)
e=records('edge.csv')
assert len(e)==21 and sum(q['flag']for q in e)==19
print('median edge',statistics.median(q['edge']for q in e))
assert all(q['flag']for q in e if q['start']<0 or q['start']>=288)
for k in (120,380):
 r=[row for row in records('profile.csv') if row['lo']==k]
 a=[q['dx'] for q in r if q['score']>=.95*max(p['score']for p in r)]
 print('near-peak offset extrema',k,min(a),max(a))
