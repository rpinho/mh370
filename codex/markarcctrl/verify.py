import csv,numpy as np
rows=list(csv.DictReader(open('scan.csv')))
assert len(rows)==40970
for name in ['fit','chart']:
 for k in [0.,-.1,.1,-1.,1.]:
  z=[r for r in rows if r['path']==name and float(r['correction_delta'])==k]
  assert len(z)==4097
  ok=[]
  for r in z:
   passed=float(r['max_timing'])<=1 and float(r['low_hz'])>=-28 and float(r['high_hz'])<=18
   assert passed==bool(int(r['pass']))
   if passed:ok.append(float(r['distance_km']))
  if name=='chart':assert not ok
  else:
   assert len(ok)=={0:42,-.1:41,.1:45,-1:23,1:61}[k]
   print(k,min(ok),max(ok))
