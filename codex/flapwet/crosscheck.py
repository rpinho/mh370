import datetime as dt,csv,math,statistics as st
from pathlib import Path
ref=Path('../../flapwetref/src/cases.csv')
key=lambda r:(r['id'],int(dt.datetime.fromisoformat(r['time']).timestamp()/3600))
rows={key(r):r for r in csv.DictReader(ref.open()) if r['native']=='dry'}
other={(r['id'],int(r['hour'])):r for r in csv.DictReader(open('history.csv')) if r['rule']=='dry'}
print(len(rows),len(other),len(rows.keys()&other.keys()))
print('unmatched by independent extraction',sorted(other.keys()-rows.keys()))
print('other screen extra starts, within 1km, ends ashore',len(rows.keys()-other.keys()),sum(float(rows[k]['shore'])<=1 for k in rows.keys()-other.keys()),sum(rows[k]['land_next']=='True' for k in rows.keys()-other.keys()))
both=sorted(rows.keys()&other.keys())
def diff(k,key):
 r=rows[k]
 return math.hypot(float(r['ex'])-float(r[key+'_x']),float(r['ny'])-float(r[key+'_y']))
for k in ['wet','prev','zero']:
 vals=[st.mean(diff(i,k) for i in both if i[0]==d)for d in sorted({t[0]for t in both})]
 print(k,len(vals),st.mean(vals))
print('max discrepancy in observed displacement',max(abs(diff(i,'zero')-float(other[i]['zero']))for i in both))
assert len(both)==len(other)==90 and len(rows)==108
assert max(abs(diff(i,'zero')-float(other[i]['zero']))for i in both)<.05
