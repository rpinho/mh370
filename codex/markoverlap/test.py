import sys,numpy as np,json,shapely as sh,xml.etree.ElementTree as ET
from pyproj import Transformer
from pathlib import Path
sys.path.insert(0,'../../markwind/src')
from field import G,R,other
def bounds(a,c,ab,abc):
 # A,B,C are misses on early, 2018 and later. AC = ABC + A(not B)C.
 return np.maximum(abc,a+c-1),np.minimum(c,abc+a-ab)
def tests():
 rng=np.random.default_rng(822)
 table=rng.dirichlet(np.ones(8),8192).reshape(-1,2,2,2)
 a=table[:,1].sum((1,2));ab=table[:,1,1].sum(1);abc=table[:,1,1,1];c=table[:,:,:,1].sum((1,2))
 u,v=bounds(a,c,ab,abc)
 true=table[:,1,:,1].sum(1)
 assert np.all((u<=true)&(true<=v))
 assert np.all(u-1e-6<abc+np.maximum(0,c-abc-(1-a)))
 for y in [u,v]:
  # A B C, A B !C, A !B C, A !B !C, !A C, !A !C
  z=np.array([abc,ab-abc,y-abc,a-ab-y+abc,c-y,1-a-c+y])
  assert z.min()>-1e-12
  assert np.max(abs(z.sum(0)-1))<1e-12
 print('8192 injected joint cells bracketed, endpoints attained')
def run():
 tests()
 T=Transformer.from_crs(4326,'+proj=aeqd +lat_0=-34 +lon_0=94 +ellps=WGS84 +units=m',always_xy=True)
 pts=np.array([[float(a)for a in q.split(',')[:2]]for pm in ET.parse(other/'raw/doc.kml').findall('.//{*}Placemark')if pm.findtext('{*}name')=='Ocean Infinity 2018 search'for q in pm.findtext('.//{*}coordinates').split()])
 line=sh.LineString(pts)
 assert not line.is_closed
 print('vertices, gap km',len(pts),R.wgs.inv(*pts[0],*pts[-1])[2]/1000)
 poly=sh.Polygon(pts)
 assert poly.is_valid
 tr=sh.union_all([sh.geometry.shape(f['geometry'])for f in json.load(open('../../marknewcoverage/src/oi-2018-coverage-traced.geojson'))['features'] if f['properties']['kind']=='covered'])
 assert tr.is_valid
 x,y=G.x,G.y
 X,Y=T.transform(x,y)
 proj=sh.transform(sh.segmentize(tr,.005),T.transform,interleaved=False)
 assert proj.is_valid
 grid=G.grid
 a,b,c,ab,abc=[1-grid['pod_'+k].astype(float)for k in ['atsb','oi18','oi2526','atsb_oi18','total_ind']]
 lo,hi=bounds(a,c,ab,abc);assert np.min(hi-lo)>-1e-6
 hi=np.maximum(lo,hi)
 mask=(grid['oi18_frac']>=.9999)&sh.contains_xy(poly,x,y)&(y<=-31)&(y>=-35.5)&(grid['mosaic_frac']>=.95)
 # Restrict to areas within the mapped latitude range and with earlier image coverage.
 print('possible double credit',mask.sum())
 dist=np.zeros_like(x)
 dist[mask]=sh.distance(proj,sh.points(X[mask],Y[mask]))/1000
 assert np.all((ab<=a+1e-6)&(ab<=b+1e-6)&(ab>=a+b-1-1e-6))
 print('central distance',*[dist[i,j]for i,j in [(317,77),(197,42),(217,42)]])
 rows=[];block=[]
 for km in [0,3,10,15,20]:
  # Insist on 4 additional km beyond each center to protect cell edges.
  use=mask&(dist>km+4)
  for label,f in [('45_75',np.load('../../markflowpath/src/45_75.npy')),('45_90',np.load('../../markflowpath/src/45_90.npy')),('base',G.B)]:
   pre=G.score(G.A,f)[0]
   m=G.blocks(pre*abc)
   L=G.blocks(pre*np.where(use,lo,abc));H=G.blocks(pre*np.where(use,hi,abc))
   old=np.unravel_index(m.argmax(),m.shape)
   low=np.unravel_index(L.argmax(),L.shape);high=np.unravel_index(H.argmax(),H.shape)
   rival=H.copy();rival[low]=0
   robust=L[low]>rival.max()
   assert np.min(L-m)>-1e-9 and np.min(H-L)>-1e-9
   def rank(q,r):
    t=q>r[old];t[old]=False
    return 1+t.sum()
   rows.append([km,use.sum(),label,*R.center(*low),*R.center(*high),robust,rank(L,H),rank(H,L),L.sum()-m.sum(),H.sum()-m.sum(),(H>=L.max()).sum()])
   for idx in dict.fromkeys([old,(39,8),(43,8),low,high]):
    block.append([km,label,*idx,*R.center(*idx),G.blocks(use)[idx],m[idx]/m.sum(),L[idx]/(H.sum()-H[idx]+L[idx]),H[idx]/(L.sum()-L[idx]+H[idx])])
 R.save('summary','margin_km removed_cells prior low_lat low_lon high_lat high_lon certain_winner old_best_rank old_worst_rank min_miss_gain max_miss_gain possible_leaders',rows)
 R.save('blocks','margin_km prior i j lat lon removed_cells baseline_share share_lower share_upper',block)
if __name__=='__main__':run()
