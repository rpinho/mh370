from delta import *
from pathlib import Path
import itertools
def run():
 a=np.load('windows.npz')
 z=(a['lower']==4)&(a['upper']==5)&(yy< -34.5)
 assert z.sum()==460 and (z&M['mask'][4,2]).sum()==448
 assert not np.any(z&M['mask'][3,2])
 assert (z&M['mask'][4,3]).sum()==460
 assert not np.any((a['lower']==a['upper'])&(a['lower']>0))
 assert not a['gray'][0].any()
 assert not (a['gray']&a['clear']).any()
 assert np.all(a['gray'][5:,z]) and np.all(a['clear'][3,z]) and not np.any((a['gray']|a['clear'])[4,z])
 assert len(list(Path('raw').glob('*handout.pdf')))==6
 # Registration perturbations of S1 against fixed official intersections. ±2 pixels in S1 correspond to ~16 km.
 rows=[]
 for steps in [1,2,3,7]:
  for i in range(6):
   scores=[]
   for u,v in itertools.product([-steps,0,steps],repeat=2):
    m=nd.shift(M['mask'][i,2].astype(int),(u,v),order=0).astype(bool)
    scores.append((z&m).sum())
   rows.append(dict(shift_grid_cells=steps,day=str(M['secondary_label'][i]),minimum=min(scores),maximum=max(scores)))
 save('shift',rows)
 # Every ArcMap image linked in primary archive kit, JACC release, date and calendar label.
 rows=[]
 for f in sorted(Path('raw').glob('2014*pdf')):
  if "cumulative"in f.name:
   u=next(v.split()[-1]for v in Path("raw/retrieved.txt").read_text().splitlines()if v.startswith(f.name))
  else:
   text=Path('raw/archive.txt').read_text().splitlines()
   u=next(s.split()[-1]for s in text if s.startswith(f.name))
  assert u.split('id_/')[-1] in Path('raw/kit.html').read_text()
  rows.append(dict(file=f.name,source=u))
 for name in ['mr001.html','mr002.html','mr003.html','mr_001-6.jpg']:
  rows.append(dict(file=name,source=url(name)))
 for name,src in [('kit.html','https://web.archive.org/web/20140408233954id_/http://www.amsa.gov.au/media/incidents/mh370-search.asp'),('jacc.html','https://web.archive.org/web/20140409220228id_/http://www.jacc.gov.au:80/media/releases/2014/april/index.aspx'),('kit2015.html','https://web.archive.org/web/20150428181608id_/http://www.amsa.gov.au:80/media/incidents/mh370-search.asp')]:rows.append(dict(file=name,source=src))
 save('snapshots',rows)
if __name__=='__main__':run()
