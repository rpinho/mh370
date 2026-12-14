from pathlib import Path
import numpy as np,ctypes as C,sys,shapely as sh
from concurrent.futures import ThreadPoolExecutor
base=Path('../../flapcoastgeo/src')
sys.path.insert(0,str(base))
import source
source.p=base.parent/'raw/gsh.zip'
w=C.CDLL('./coast.so')
w.coast_init.argtypes=[C.c_char_p]
w.coast_hit.argtypes=[C.c_double]*4;w.coast_hit.restype=C.c_double
w.coast_hits.argtypes=[C.c_size_t]+[C.c_void_p]*5;w.coast_hits.restype=None
w.coast_close.restype=None
def batch(pts):
 a=np.ascontiguousarray(pts.T,dtype='f8')
 out=np.empty(len(pts))
 w.coast_hits(len(pts),*[row.ctypes.data for row in a],out.ctypes.data)
 return out
def init():
 assert np.isnan(w.coast_hit(40,-20,40,-19))
 assert w.coast_init(b'nonexistent')!=0
 assert w.coast_init(str(base/'shore.bin').encode())==0
 assert np.isnan(w.coast_hit(40,np.nan,40,-19))
 assert np.isnan(w.coast_hit(np.inf,-20,40,-19))
 assert np.isinf(w.coast_hit(95,-30,90,-34))
def groups():
 cells=[];tiny=[]
 for ident,p in source.polygons():
  a=p[:-1];b=p[1:]
  lo=np.minimum(a,b);hi=np.maximum(a,b)
  keep=(lo[:,0]<=66)&(lo[:,1]<=-2)&(hi[:,0]>=17)&(hi[:,1]>=-37)
  if keep.any():cells.append(np.stack([a[keep],b[keep]],axis=1))
  if keep.all()and (np.ptp(p,axis=0)<.02).all():
   ring=sh.Polygon(p)
   if ring.is_valid and ring.area>1e-12:tiny.append((ident,ring))
 return np.concatenate(cells),tiny
def buildref(seg):
 # Use original coordinate edges, clipping only after true intersection.
 return sh.STRtree(sh.linestrings(seg))
def oracle(tree,pts):
 lines=sh.linestrings(pts.reshape(-1,2,2))
 jj,ss=tree.query(lines,predicate='intersects')
 hits=sh.intersection(lines[jj],tree.geometries[ss])
 q,ids=sh.get_coordinates(hits,return_index=True)
 j=jj[ids];inside=(q[:,0]>=17)&(q[:,0]<=66)&(q[:,1]>=-37)&(q[:,1]<=-2)
 # Projection obviates sh.line_locate_point uncertainty on shared vertices.
 p=pts[j,:2];r=pts[j,2:]-p
 t=np.sum((q-p)*r,axis=1)/np.sum(r*r,axis=1)
 lo,hi=np.full(len(pts),np.inf),np.full(len(pts),-np.inf)
 np.minimum.at(lo,j[inside],t[inside]);np.maximum.at(hi,j[inside],t[inside])
 return lo,hi
logs=[]
def log(*z):
 logs.append(' '.join(map(str,z)));print(logs[-1],flush=True)
def verify(label,pts,tree,expect=None):
 # Run the C routine on both orientations while GEOS constructs reference.
 with ThreadPoolExecutor(2)as pool:
  rev=pool.submit(batch,pts[:,[2,3,0,1]])
  direct=pool.submit(batch,pts)
  lo,hi=oracle(tree,pts)
  one,two=direct.result(),rev.result()
 if expect is not None:assert np.isfinite(lo).mean()>=expect
 d=[]
 for x,y in [(one,lo),(two,1-hi)]:
  assert not np.isnan(x).any()
  assert (x>=0).all() and ((x<=1)|(x==np.inf)).all()
  mask=np.isfinite(x)
  bad=np.flatnonzero(mask!=np.isfinite(y))
  assert not len(bad),(label,len(bad),pts[bad[:3]],x[bad[:3]],y[bad[:3]])
  d.append(abs(x[mask]-y[mask]).max(initial=0))
 assert max(d)<1e-8,(label,d)
 log(label,'paths',len(pts),'hits',np.isfinite(lo).sum(),'different first/last',(hi-lo>1e-7).sum(),'max fraction error both directions',f'{max(d):.3e}')
 return one,two
def run():
 init()
 seg,tiny=groups()
 tree=buildref(seg)
 log('regional candidate segments',len(seg),'tiny valid rings <0.02deg in both axes',len(tiny))
 rng=np.random.default_rng(260718)
 q=rng.uniform([14,-40],[69,1],size=(40000,2))
 ends=q+rng.normal(scale=.44,size=q.shape)
 verify('random',np.column_stack((q,ends)),tree)
 q=rng.uniform([17,-37],[66,-2],size=(10000,2))
 verify('moderate',np.column_stack((q,q+rng.normal(scale=2,size=q.shape))),tree)
 selected=seg[rng.integers(0,len(seg),20000)]
 r=selected[:,1]-selected[:,0];L=np.linalg.norm(r,axis=1)
 rot=np.stack((-r[:,1],r[:,0]),axis=1)/L[:,None]
 p=selected[:,0]+r*rng.uniform(.1,.9,size=(len(r),1))
 d=rot*rng.uniform(.0001,.2,size=(len(r),1))
 frac=rng.uniform(.02,.98,size=(len(r),1))
 valid=(p[:,0]>17)&(p[:,0]<66)&(p[:,1]>-37)&(p[:,1]<-2)&(L>0)
 pts=np.column_stack((p-d*frac,p+d*(1-frac)))[valid]
 hits,rev=verify('injected coast normals',pts,tree,1)
 assert np.all(hits<=frac[valid,0]+1e-8)
 assert np.all(rev<=1-frac[valid,0]+1e-8)
 # Shortened negatives chosen with known first-hit fraction, checked against oracle.
 use=hits>.0001;short=pts[use].copy()
 short[:,2:]=short[:,:2]+(short[:,2:]-short[:,:2])*hits[use,None]*.925
 before,_=verify('just before first coast',short,tree)
 assert not np.isfinite(before).any()
 shifted=pts.copy()
 shifted[:,0::2]+=rng.choice([-2.,2.],len(pts))[:,None]
 verify('displaced coast normals',shifted,tree)
 tiny_shapes=np.array([r for _,r in tiny]);inner=sh.get_coordinates(sh.point_on_surface(tiny_shapes));idx=rng.integers(len(inner),size=8192)
 ang=rng.uniform(0,np.pi,len(idx))
 vec=np.stack([np.cos(ang),np.sin(ang)],axis=1)*.032
 qt=np.column_stack((inner[idx]-vec,inner[idx]+vec))
 assert np.all(sh.contains_xy(tiny_shapes[idx],inner[idx,0],inner[idx,1]))
 assert not sh.contains_xy(tiny_shapes[idx],qt[:,0],qt[:,1]).any()
 assert not sh.contains_xy(tiny_shapes[idx],qt[:,2],qt[:,3]).any()
 one,two=verify('tiny island entry exit',qt,tree,1)
 assert (one<.5).all() and (two<.5).all()
 verify('interior exit',np.column_stack((inner[idx],inner[idx]+vec)),tree,1)
 # Both endpoints far beyond bounds. Diagonal, horizontal, vertical and exact boundaries.
 q=rng.uniform([14,-40],[69,1],size=(1800,2))
 verify('south-north off-grid',np.column_stack((q[:,0],np.full(len(q),-42.),q[:,0],np.full(len(q),2.))),tree)
 verify('west-east off-grid',np.column_stack((np.full(len(q),14.),q[:,1],np.full(len(q),69.),q[:,1])),tree)
 axis=np.array([[17,-37,17,-2],[66,-37,66,-2],[17,-37,66,-37],[17,-2,66,-2],[10,-37,73,-2],[10,-2,73,-37]])
 verify('exact domain edges and diagonals',axis.astype(float),tree)
 # Vertex starts, zero-length paths and collinear overlap, excluding regional truncation.
 use=seg[((seg[:,:,0]>=17)&(seg[:,:,0]<=66)&(seg[:,:,1]>=-37)&(seg[:,:,1]<=-2)).all(axis=1)]
 q=use[rng.choice(len(use),8192,replace=False)]
 v=q[:,0];b=q[:,1];d=b-v
 assert np.max(batch(np.column_stack((v,v))))==0
 assert np.max(batch(np.column_stack((v,b))))==0
 assert np.max(batch(np.column_stack((v,v+rng.normal(scale=.05,size=v.shape)))))==0
 assert np.isinf(w.coast_hit(55,-33,55,-33))
 log('8192 stationary boundary, 8192 overlap and 8192 departing vertex controls passed')
 # Fractional edge start coordinates may have one-ulp non-collinearity.
 c=use[:,0]+.1234*(use[:,1]-use[:,0]);d=use[:,0]+.8766*(use[:,1]-use[:,0])
 assert (batch(np.column_stack((c,d)))==0).all()
 assert (batch(np.column_stack((d,c)))==0).all()
 assert (batch(np.column_stack((c,c)))==0).all()
 rng=np.random.default_rng(3)
 free=c+rng.normal(scale=.2,size=c.shape)
 assert np.max(batch(np.column_stack((c,free))))==0
 assert np.max(batch(np.column_stack((free,c))))<=1
 log('rounded starts and ends on coast with random other endpoint',len(c))
 log('rounded fractional starts and collinear endpoints checked',len(c),'in both directions plus stationary')
 w.coast_close();assert np.isnan(w.coast_hit(55,-33,55,-33))
 Path('audit.txt').write_text('\n'.join(logs)+'\n')
if __name__=='__main__':run()
