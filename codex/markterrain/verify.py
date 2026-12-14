from setupgrid import *
from rays import critical
def read(p):return list(csv.DictReader(open(p)))
def run():
 blind=read('blind.csv');val=read('rays.csv');rough=read('rough.csv');line=read('linescan.csv')
 assert len(blind)==len(rough)==10 and len(val)==900 and len(line)==95
 assert sum(int(q['blocked'])for q in val)==0
 assert max(float(q['worst_any_H'])for q in val)<8.27
 for s,r in enumerate(blind):
  ids,o,p,d=make(s,0)
  good=ids==int(r['pixel']);assert good.sum()==1
  x=o[good][0];y=p[good][0]
  t=float(r['t']);u=y+t*(x-y)
  v=np.array([float(r[k])for k in ['neg_i','neg_j']])
  rad=float(r['rad_cells']);point=np.rint(u)
  assert all(np.linalg.norm(a-b)>rad for a in [x,y,point]for b in [u,v])
  assert all(np.all(abs(a-point)+rad<.5)for a in [u,v])
  assert np.linalg.norm(u-v)>2*rad
  mid=sample(u);h=(1-t)*sample(y)+t*(sample(x)+20)
  assert 0<h-mid<5
  assert abs(h-mid-float(r['sight_clearance']))<1.e-6
  # Independent AEQD and WGS84 check of cross-track distance from interpolation endpoint positions.
  geod=pyproj.Geod(ellps='WGS84')
  actual=geod.inv(*ll(*o.T),*ll(*p.T))[2]
  assert np.max(abs(actual-d))<.001
  assert abs(float(rough[s]['depth'])+sample(ij(*centers[s])))<1.e-5
 # Diameter and slope-increment test for a perturbation Lipschitz along a fixed path.
 g=np.random.default_rng(415);n=8192
 t=g.uniform(.001,.999,n);d=g.uniform(40,160,n);m=g.uniform(.01,.15,n)
 f=g.uniform(-1,1,n);u=f+d*m*t*g.uniform(-1,1,n);v=f+d*m*(1-t)*g.uniform(-1,1,n)
 dg=f-u*(1-t)-v*t
 cap=2*d*m*t*(1-t)
 assert np.all(dg<=cap)
 equality=f-(f-d*m*t)*(1-t)-(f-d*m*(1-t))*t
 assert np.allclose(equality,cap,atol=1e-10)
 print('Perturbation envelopes and tight witnesses',n)
 # Nondetection witness on a plane exactly when 2 d m > H near t=0
 n0=8192;o=g.uniform(1,3,(n0,2));p=g.uniform(1,3,(n0,2))
 q=critical(o,p,z=np.ones((5,5)),up=2*d*m)[0]
 assert max(abs(q-2*d*m))<1e-9
 # Confirm angular and relief ordering for summary.
 start=[q for q in line if q['view']=='0']
 assert len(start)==32 and sum(float(q['relief'])>40 for q in start)==4 and sum(float(q['high_above_start'])>40 for q in start)==2
 assert max(float(q['relief'])for q in start)>55
 print('Rows checked',len(line),len(rough),len(blind),len(val))
 # Worst cross-view summary by paired shift scenario.
 for view in [0,1]:
  for H in [20,40,80]:
   rows=[r for r in val if int(r['view'])==view and int(r['height'])==H]
   sets={tuple(r[k]for k in ['kind','di','dj'])for r in rows}
   assert len(sets)==15
   def sub(key):return [r for r in rows if tuple(r[k]for k in ['kind','di','dj'])==key]
   base=sub(('bi','0','0'))
   assert sum(int(r['N'])for r in base)==30378
   n=[sum(int(r['slant_fail'])for r in sub(k))for k in sets]
   print('view',view,'H',H,'rays',sum(int(r['rays'])for r in base),'slant misses',sum(int(r['slant_fail'])for r in base),'range',min(n),max(n))
   assert sum(int(r['slant_fail_flat'])for r in rows)==0
   if H<80:assert max(n)==0
   if H==80 and view==0:assert min(n)==6 and max(n)==18 and all(r['site']=='9'for r in rows if int(r['slant_fail'])>0)
if __name__=='__main__':run()
