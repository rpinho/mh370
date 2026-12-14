from pathlib import Path
from collections import defaultdict
from scipy.interpolate import RegularGridInterpolator
import csv,numpy as np,gzip,datetime as dt
R=Path('../../flappassage/src')
z=np.fromfile('../../flapcoastgeo/src/coast.bin',dtype='<f4').reshape(1401,1961)
coast=RegularGridInterpolator((np.linspace(-37,-2,1401),np.linspace(17,66,1961)),z)
def dt6(s):return int(dt.datetime.fromisoformat(s).replace(tzinfo=dt.timezone.utc).timestamp()/21600)
def risk(t,keep):return 1-.85**np.bincount(np.array(t)[keep]%4,minlength=4)
rng=np.random.default_rng(135026)
for _ in range(4096):
 n=int(rng.integers(1,121));t=np.arange(n);mask=rng.random(n)<.35
 truth=[1-.85**int(mask[j::4].sum())for j in range(4)]
 assert np.allclose(risk(t,mask),truth)
 assert np.allclose(risk(t+3,mask),np.roll(truth,3))
 assert not risk(t,mask&False).any()
 assert abs(np.mean(risk(np.arange(4),np.ones(4,bool)))-.15)<1e-12
def calc():
 study={r['id']:r for r in csv.DictReader(open(R/'primary_events.csv'))if r['site']=='Reunion100'}
 paths=defaultdict(list)
 with gzip.open(R/'raw/gdp.csv.gz','rt')as f:
  reader=csv.DictReader(f);next(reader)
  for r in reader:
   if r['ID'] in study:paths[r['ID']].append((dt6(r['time']),float(r['latitude']),float(r['longitude'])))
 records=[]
 for key,r in study.items():
  t0=dt6(r['time']);t1=min(t0+120,dt6(r['when']))
  a=sorted(paths[key]);t,y,x=np.array(a).T
  assert np.all(np.diff(t)>0)
  ii=t==t0
  assert ii.sum()==1 and abs(y[ii][0]-float(r['entry_lat']))<1e-6 and abs(x[ii][0]-float(r['entry_lon']))<1e-6
  ii=(t>=t0)&(t<t1);u=t[ii].astype(int);v=y[ii];w=x[ii]
  assert len(u)<=120
  box=(v>=-21.8)&(v<=-20.2)&(w>=54.5)&(w<=56.5)
  gate=box&(coast(np.stack([v,w],axis=1))<=25)
  rb,rg=risk(u,box),risk(u,gate)
  assert (rg<=rb).all()
  records.append([key,r['result'],r['drogue'],len(u),t1-t0-len(u),*rb,*rg])
 return records
records=calc()
def save(f,h,r):
 with open(f+'.csv','w')as g:
  w=csv.writer(g,lineterminator='\n');w.writerow(h.split());w.writerows(r)
save('passage','id outcome drogue observed missing box00 box06 box12 box18 gate00 gate06 gate12 gate18',records)
rows=[]
for drogue in ['all','lost','attached']:
 for result in ['all','escape','ground','retained']:
  z=[r for r in records if (drogue=='all'or r[2]==drogue)and(result=='all'or r[1]==result)]
  if not z:continue
  a=np.array([r[5:]for r in z]).reshape(-1,2,4);d=a.mean(2)
  perm=rng.integers(4,size=(16384,len(a)))
  samples=a[np.arange(len(a)),:,perm].sum(1)
  assert np.max(abs(samples.mean(0)-d.sum(0)))<.09
  rows.append([drogue,result,len(a),sum(r[4]for r in z),*(d>0).sum(0),*d.sum(0),*d.mean(0),*a.mean(0).min(1),*a.mean(0).max(1)])
save('real','drogue result n missing ever_box ever_gate box_expected gate_expected box_frac gate_frac box_lo gate_lo box_hi gate_hi',rows)
