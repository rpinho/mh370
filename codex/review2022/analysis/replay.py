"""Offline by default. Flags --figures, --mirror for local PDF, --archive for explicit rebuild."""
from measure import *
import sys,hashlib,checkfig,refine,compare,measure,centers
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def source_checks():
 rows=list(csv.DictReader(open('data/tiles.csv')))
 assert len(rows)==7447 and len(set((r['i'],r['tile']) for r in rows))==7447
 for i in range(4):
  present={int(z['tile']):int(z['positive']) for z in rows if int(z['i'])==i}
  h=headers[str(i)];w=h['w'];cols=h['cols']
  b=np.arange(((h['h']+511)//512)*cols)
  x=h['x']+((b%cols)*512+256)*h['dx'];y=h['y']-((b//cols)*512+256)*h['dy']
  d=geo.inv(x,y,np.full_like(x,cx),np.full_like(y,cy))[2]
  assert set(b[d<76300])==set(present)
  with np.load('data/mask'+str(i)+'.npz') as f:
   assert set(map(int,f.files))=={k for k,n in present.items() if n}
   for k in f.files:assert np.unpackbits(f[k]).sum()==present[int(k)]
 x,y,aa=grid(20)
 for p in features().values():
  q=compare.raster(p,x[::17],y[::21])
  assert np.array_equal(q,sh.contains_xy(p,x[None,::17],y[::21,None]))
def tests():
 r=lambda name:list(csv.DictReader(open(name+'.csv')))
 native={i:float(a['40']) for i,a in enumerate(r('native')[:4])}
 for q in r('radial'):
  if q['nm']=='40' and q['step']=='5':
   for i in range(4):assert abs(native[i]-float(q[names[i]]))<.15
   assert abs(float(q['total'])-17240.38)<.02
 assert all(float(q['pct100'])==100 for q in r('fine') if q['id'].startswith('LPD') and q['layer']=='native')
 assert all(float(q['pct100'])==0 for q in r('fine') if q['id'] in ('new5','new6') and q['layer']=='native')
 assert len(r('inside'))==2
def main():
 hashes=json.loads(Path('expected.json').read_text())
 if '--archive' in sys.argv:
  import convert
  convert.main()
 for p,h in hashes.items():
  if p.startswith('data/'):assert sha(p)==h,p
 source_checks()
 if '--mirror' in sys.argv:checkfig.verify()
 checkfig.reference();centers.count()
 measure.run()
 compare.main();compare.assess();compare.prior()
 refine.contacts();refine.refine();refine.holes()
 tests()
 for p,h in hashes.items():assert sha(p)==h,p
 print('Verified 7,447 native blocks, 36 fitted symbol positions, clipped masks, radial estimates, holes, prior sites and all CSV digests.')
 if '--figures' in sys.argv:
  import draw
  draw.draw()
if __name__=='__main__':main()
