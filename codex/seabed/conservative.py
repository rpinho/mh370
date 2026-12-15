from globalcheck import *
from shapely.ops import nearest_points
def wfs(k):
 return s.geometry.shape(json.loads(Path(k+'.geojson').read_text())['features'][0]['geometry'])
def run():
 with np.load('dist.npz') as f:
  d={k:f[k] for k in f.files}
 t=project()
 print('repair',flush=True)
 gs=[s.transform(wfs(k),t.transform,interleaved=False).buffer(0) for k in ['dt','dh','ph']]
 cov=s.union_all(gs)
 s.prepare(cov)
 pts=d['p']
 inside=s.contains_xy(cov,pts[:,0],pts[:,1])
 g=d['geo'].copy()
 g[inside]=0
 print('inside',np.sum(inside),flush=True)
 # distance to polygon boundaries by clipped 10 km tiles. Only positive-clearance points can change.
 sel=np.flatnonzero(g>0)
 cells=np.floor(pts[sel]/10000).astype(int)
 codes=cells[:,0]*10000+cells[:,1]
 for c in np.unique(codes):
  ix=sel[codes==c]
  l,b=np.floor(pts[ix[0]]/10000)*10000
  patch=s.clip_by_rect(cov,l-21000,b-21000,l+31000,b+31000)
  z=s.distance(s.points(pts[ix]),patch)/1000
  g[ix]=np.where(np.isfinite(z),np.minimum(d['geo'][ix],z),d['geo'][ix])
 d['geo']=g
 np.savez('dist_wfs.npz',**d)
 summarize('dist_wfs.npz','global_wfs.csv')
if __name__=='__main__':run()
