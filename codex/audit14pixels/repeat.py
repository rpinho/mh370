from footprint import *
import sys
from collections import defaultdict
def make(arm,kml):
 arc=SeventhArc(kml)
 needed=[line.split()[0] for line in open('phase.sha256')]
 files={}
 for path in arm.rglob('*.kml'):
  digest=hashlib.sha256(path.read_bytes()).hexdigest()
  if digest in needed:files[digest]=path
 dwell=[classify_transit_vs_dwell(parse_kml_fixes(files[h]),arc)['sustained_auv_dwell'] for h in needed]
 out={}
 for radius in [3.,5.5,8.]:
  group=[build_footprint_geom_m(x,radius)for x in dwell]
  for ids,tag in [('23','official'),('234','contract'),('1234','all')]:
   if radius!=5.5 and tag!='all':continue
   z=geom_m_to_wgs84(make_valid(unary_union([group[int(i)-1]for i in ids])))
   out[tag+'_'+ids+'_r'+str(radius).replace('.','p')]=z
 return out
def compute(src,geoms):
 total=defaultdict(lambda:np.zeros(960))
 for k in range(25,40):
  with rasterio.open(src/f'bathy_S{k}_{k+1}.tif')as d: t=d.transform;shape=d.shape;box=d.bounds
  if not any(z.bounds[1]<=box.top and z.bounds[3]>=box.bottom for z in geoms.values()):continue
  with np.load('grid%d.npz'%k)as g:
   ix,area,tow,a,v,o,l,keep=[g[n] for n in 'ix area tow auv v o alpha keep'.split()]
  h,w=shape
  if k>=32:
   with np.load('sample%d.npz'%k)as f:n=(f['flags'].reshape(h,7,w,7).transpose(0,2,1,3)[keep]>0).mean((1,2))
  else:n=np.zeros(len(ix))
  masks={'original':(l|v).astype(float),'native':n}
  for case,geom in geoms.items():
   b=rasterize_geom_wgs84(geom,shape,t)[keep]
   if not b.any():continue
   def add(tag,value):
    total[case+'__'+tag]+=np.bincount(ix,area*b*value,minlength=960)
   add('area',1.)
   for name,m in masks.items():
    # U, T, A, B are disjoint. Assume the original model inside each coarse terrain element.
    U=(1-m)*(~o);T=m*(~o);A=(1-m)*o;B=m*o
    for key,val in {'new_area':U,'new_gain':U*a,'tow_gain':T*a*(1-tow),'oi_gain':A*a*(1-a),'both_gain':B*a*(1-a)*(1-tow),
                    'nested_gain':U*a+T*np.maximum(a-tow,0),'direct':a*(1-m*tow)*(1-o*a)}.items():
     add(name+'_'+key,val)
  print(k)
 out={k:v.reshape(60,16) for k,v in total.items()}
 check=dict(np.load('grid_pods_cache.npz'))
 for c in geoms:
  def read(name):return out[c+'__'+name]
  for mask in ['original','native']:
   z=sum(read(mask+'_'+part+'_gain')for part in ['new','tow','oi','both'])
   np.testing.assert_allclose(z,read(mask+'_direct'),atol=1e-9,rtol=1e-11)
  for q,y in [(read('area'),check['armada_km2_'+c]),(read('original_new_area'),check['armada_new_km2_'+c]),(read('original_direct')/check['area_km2'],check['pod_eff_'+c]-check['pod_eff_2018'])]:
   print(c,np.max(abs(q-y)))
   np.testing.assert_allclose(q,y,atol=1e-9,rtol=1e-11)
 np.savez_compressed('repeat.npz',**out)
if __name__=='__main__':
 src,arm,kml=map(Path,sys.argv[1:])
 compute(src,make(arm,kml))
