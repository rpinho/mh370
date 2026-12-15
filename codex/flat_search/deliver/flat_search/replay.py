"""Offline candidate replay or full GA re-decode with --full."""
import csv,pathlib,sys,hashlib,json
from pathlib import Path
import screen,challenge,terrain,design,acquire,third,stress,csiro,audit,view,map_plot
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def previous():return [tuple(map(int,r)) for r in csv.reader(open('previous.txt'))]
def check_plan():
 for line in open('lock.txt'):
  h,k=line.strip().split()
  assert h==sha(k)
 design.references=previous
 terrain.references=previous
 new=list(design.design())
 prior=list(csv.reader(open('metadata.csv')))[1:]
 assert [[str(x) for x in row] for row in new]==prior
def full():
 for rec in csv.reader(open('ranges.csv')):
  row=acquire.decode(*map(int,rec[:3]))
  assert list(map(str,row))==rec
 third.extract()
 csiro.build()
 terrain.coverage()
 screen.run()
def subset():
 stats=challenge.read('stats')
 by={a['block']:a for a in stats}
 roots=screen.sites();rows=[];known=[]
 with screen.np.load('relief.npz') as ds:
  for b,(x,y) in roots.items():
   if isinstance(b,int):
    if str(b) not in by:continue
    a=by[str(b)]
    if a['n4']=='0' and a['n5']=='0':continue
   summ,v=screen.analyze((b,x,y,ds[str(b)]))
   if type(b)==str:known+=v;continue
   assert {k:str(q) for k,q in summ.items()}==a
   rows+=v
 screen.save('fields',rows)
 screen.save('controls',known)
 for t in [4,5]:screen.save('passed'+str(t),screen.suppress(rows,t))
def tests():
 data=challenge.read
 assert len(data('coverage'))==700 and len(data('stats'))==659
 assert sum(int(a['flat']) for a in data('stats'))==65356
 assert len(data('passed5'))==11 and len(data('passed4'))==33
 assert data('challenge5')[0]['as_good']=='28'
 assert sum(a['escalate']=='1' for a in data('challenge5'))==0
 assert sum(int(a['match15'] or 0)>=3 for a in data('challenge5'))==1
 assert not any(a['pass5']=='1' for a in data('controls'))
 for name,h in json.load(open('expected.json')).items():
  assert sha(name)==h,name
 print('Numerical tests and CSV digest checks passed.')
if __name__=='__main__':
 check_plan()
 if '--test' not in sys.argv:
  if '--full' in sys.argv:full()
  else:subset()
  challenge.run(5);challenge.run(4);third.run();stress.run();csiro.inspect();audit.run()
  if '--figures' in sys.argv:
   audit.lead();view.strongest();view.atlas(5);view.atlas(4);map_plot.coverage_map();map_plot.examples()
 tests()
