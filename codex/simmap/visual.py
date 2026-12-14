from geo import *
from features import view
import shapely as shp,json
from shapely.geometry import shape
from scipy.ndimage import label
from scipy.spatial import cKDTree
def outlines(n):return [shape(q['geometry']) for q in json.load(open(n+'.geojson'))['features']]
def layout(dl=.0014,dw=250,shift=0):
 y=np.arange(-39.,-33.+1e-7,dl)+shift*dl
 x=contours(y,0,0,'hermite',18400.)
 az=g.inv(x,y,contours(y+.00001,0,0,'hermite',18400.),y+.00001)[0]+90
 r=np.arange(-50000,50000.01,dw)+dw*shift
 return (*g.fwd(*np.broadcast_arrays(x[:,None],y[:,None],az[:,None],r))[:2],y,r)
def inside(t,x,y):
 shp.prepare(t);return shp.contains_xy(t,x,y)
def geometry():
 z=outlines('areas');o=outlines('oi_coverage');a=outlines('atsb_coverage')
 return (shp.union_all(z[:6]+a),shp.union_all(z[6:11]+[z[25]]+[o[i]for i in [0,2,3,6]]),z[1],shp.union_all(z[11:13]+[o[1]]))
def verify():
 D=dict(np.load('display.npz'))
 rng=np.random.default_rng(35534)
 for k in range(4):
  L,T,dx,dy,w,h=D['ref'+str(k)]
  i,j=np.nonzero(D['mask'+str(k)]>0)
  ids=rng.choice(len(i),10000)
  a=i[ids];b=j[ids]*8+rng.integers(0,8,10000)
  u,v=L+dx*(b+.5),T-dy*(a+.5)
  r=np.unpackbits(D['mask'+str(k)][a,b//8,None],axis=1)[np.arange(len(a)),b%8].astype(bool)
  assert (r==view(D,u,v)[:,k]).all() and sum(r)>4096
  assert not view(D,u+20,v).any()
  print(k,sum(r),'random positives and',len(r)-sum(r),'random negatives 10000 shifted negatives')
def scan(shift):
 D=dict(np.load('display.npz'));a,o,gap,proposed=geometry()
 x,y,t,r=layout(shift=shift);pos=view(D,x.ravel(),y.ravel()).any(1).reshape(x.shape)
 b,n=label(~pos,structure=np.ones((3,3)))
 ext=np.unique(np.r_[b[[0,-1]].ravel(),b[:,[0,-1]].ravel()]);exterior=np.isin(b,ext)
 print('n,visible,components,exterior,internal',pos.size,pos.sum(),n,len(ext)-1,((~pos)&~exterior).sum())
 p=np.stack([x*96,y*112],-1)
 # A chord length scaled up to dominate true distance in local km for this latitude band
 tree=cKDTree(p[pos])
 i,j=np.where(~pos);d=tree.query(p[i,j])[0]
 sel=d>1.0
 print('centers past 1km screen',sum(sel),sum(sel&~exterior[i,j]))
 i=i[sel];j=j[sel];d=d[sel];u=x[i,j];v=y[i,j]
 internal=~exterior[i,j]
 history=inside(a,u,v)
 later=inside(o,u,v);plan=inside(proposed,u,v);oldgap=inside(gap,u,v)
 inside_1=inside(o.buffer(.0089),u,v)
 print('history/oi/gap',history.sum(),later.sum(),oldgap.sum())
 print('distance stats minimum abs cross offset',flush=True)
 for name,q in [('outside later',~later),('history',history),('internal',internal),('oldgap',oldgap),('historical and no later',history&~later),('history 1 km past later',history&~inside_1),('oldgap no later',oldgap&~later),('external beyond all',~later&~history)]:
  print(name,sum(q),np.percentile(abs(r[j[q]]),[0,5,50,95,100])if q.any()else None)
 mask=(~inside_1)&(history|internal)
 base=np.zeros_like(pos);base[i[mask],j[mask]]=True
 cat,n=label(base,structure=np.ones((3,3)))
 rows=[]
 for c in range(1,n+1):
  m=cat[i,j]==c;k=np.flatnonzero(m)[np.argmin(abs(r[j[m]]))]
  rows.append(dict(shift=shift,c=c,n=m.sum(),x=u[k],y=v[k],r=r[j[k]],dmax=d[m].max(),minr=r[j[m]].min(),maxr=r[j[m]].max(),oldgap=oldgap[k],plan=plan[k],internal=internal[k]))
 print('regions',len(rows),sorted(rows,key=lambda q:abs(q['r']))[:5])
 return rows
if __name__=='__main__':
 verify()
 rows=scan(0)+scan(.5)
 if rows:save('visual',rows)
