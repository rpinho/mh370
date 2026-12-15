"""Run from analysis/ with Python, NumPy, SciPy and Pillow. No network."""
import sys, json, hashlib
from pathlib import Path
from shadow import *
import followup, wreck, bands, synthetic

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check_file(p):
 for line in Path(p).read_text().splitlines():
  sha,f=line.split('  ',1);assert digest(f)==sha,f
def rows(name):
 return list(csv.DictReader(open(name+'.csv')))
def algorithm():
 for az in [0,23.56,90,180,225.,359.97]:
  assert delta(bearing(unit(az)),az)<1.e-6
  assert abs(unit(az)@unit(az+90))<1.e-6
 assert set(match(np.array([[1,1],[1,0]],bool),np.array([[1,18],[13,1]])))=={(0,1),(1,0)}
 assert len(match(np.ones((2,1),bool),np.array([[7],[2]])))==1
 assert len(match(np.zeros((0,3),bool),np.zeros((0,3))))==0
 f=Field('DT_FE0086');g=Group(f)
 assert len(g.dark)==5 and sum(p.seam>30 for p in g.dark)==3
 assert abs(f.h-230.5945664)<1.e-5
 assert all(4.9<v<5.3 for v in f.px)
 for k in ('DT_FE0086','DT_FE0152','DT_FE0150','AUV_FS0056'):
  x=Field(k);y=Field('Web_'+k.split('_')[1]);assert x.complete and y.complete
  for t in [x,y]:
   assert abs(t.X[np.argmin(abs(t.X))])<t.px[0]/2
   assert abs(t.Y[np.argmin(abs(t.Y))])<t.px[1]/2
def main():
 check_file('lock.txt')
 expected=json.loads(Path('expected.json').read_text())
 for p,h in expected.items():
  if not p.endswith('.csv') or p.startswith('data/'):assert digest(p)==h,p
 algorithm()
 report();followup.run();wreck.run();bands.run();synthetic.run()
 for p,h in expected.items():assert digest(p)==h,p
 assert len(rows('sites'))==25 and len(rows('injections'))==192
 assert all(float(r['nearestWebPeak'])<7 for r in rows('correspondence') if r['site']=='DT_FE0086')
 assert all(int(r['central'])==0 for r in rows('sites') if r['site']=='DT_FE0152')
 if '--figures' in sys.argv:
  import figures
  figures.main()
 print('Verified data, locks, geometry, pairing, all 15 result tables, 25 site/image combinations, and 192 synthetic or unmodified tests.')
if __name__=='__main__':main()
