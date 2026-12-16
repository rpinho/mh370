import csv,numpy as np
from route import run,tracks
def rows(name):
 return [{k:float(v) for k,v in r.items()} for r in csv.DictReader(open(name+'.csv'))]
b=rows('best');a=rows('full')
assert len(a)==1025 and len(b)==25
def ok(r,radius=750,timing=30,endpoint=False):
 return r['rms_us']<=timing and r['target_m']<=radius and r['rms_hz']<=6 and abs(r['fuel_proxy'])<=500 and (not endpoint or abs(r['arc7_lat']+35.6)<=.04)
with open('checks.csv','w')as f:
 w=csv.writer(f);w.writerow('km angle primary peak_bank best_us centre_distance_m'.split())
 for p in b:
  g=[r for r in a if r['km']==p['km'] and r['angle']==p['angle']]
  assert len(g)==41 and min(q['rms_us']for q in g)==p['rms_us']
  assert abs(p['to_centre_m']-p['km']*1000)<=p['tight_m']+.01
  assert any(ok(q) for q in g)==ok(p)
  diag=[]
  out=run(tracks['image_35.6S'],180,p['entry_delay'],p['leg_delay'],10,exitshift=p['duration_delay'],command=24.4,diagnostics=diag,spacing=.25,goal=[p['lat'],p['lon']])
  peak=max(q[3]for q in diag)
  assert abs(out[1]-p['tight_us'])<1e-6
  w.writerow([p['km'],p['angle'],ok(p),peak,p['tight_us'],p['to_centre_m']])
  if ok(p):
   print(p['km'],p['angle'],round(p['tight_us'],5),round(p['arc7_lat'],4),round(peak,4),flush=True)
   assert peak<25
for radius,timing,end in [(750,30,False),(100,30,False),(1852,30,False),(750,30,True),(750,31,False)]:
 counts=[]
 for km in [.75,1.5,3.]:
  counts.append(sum(any(ok(q,radius,timing,end) for q in a if q['km']==km and q['angle']==angle)for angle in range(0,360,45)))
 print(radius,timing,end,*counts,sum(counts))
print('better',sum(q['tight_us']<b[0]['tight_us']for q in b),'max miss',max(q['tight_m']for q in b),'max delta',max(abs(q['tight_us']-q['rms_us']) for q in b))
