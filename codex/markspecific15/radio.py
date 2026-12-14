from tight import *
import json,shapely as shp
def rows():
 return [(int(r['component']),float(r['test_lon']),float(r['test_lat']))for r in read('primary_refined')if r['has_disk']=='yes']
def outlines(n):
 return [shp.geometry.shape(q['geometry']) for q in json.load(open(n+'.geojson'))['features']]
def vectors(p,m,t,theta,sign):
 f,v,_,_=curve(p,m)
 times=t[:,None]+delay*np.arange(2)
 q=f(times);q[...,:2]-=p[-1,:2]
 return rotate(q,theta[:,None],sign[:,None]),rotate(v(times),theta[:,None],sign[:,None])
def testbase():
 grids=[]
 for k,p in data():
  if k not in (3,4,5):continue
  window={3:(542.,551.),4:(406.,415.),5:(1865.,1874.)}[k]
  time,angle=np.meshgrid(np.arange(*window,.125),np.arange(0,720,15.))
  t=time.ravel();a=angle.ravel();s=np.where(a>=360,-1,1)
  q,v=vectors(p,'s2',t,a,s)
  grids.append((t,a%360,s,np.full(len(t),k),q,v))
 return tuple(np.concatenate(arr)for arr in zip(*grids))
def signed(q,tf):
 z=shp.transform(q,tf.transform,interleaved=False)
 pt=shp.Point(0,0)
 return (-1 if z.contains(pt)else 1)*pt.distance(z.boundary if 'Polygon'in z.geom_type else z)/1000
def maps():
 z=outlines('areas');o=outlines('oi_coverage')
 curves={'web18':shp.union_all(z[6:11]),'other18':o[0],'web25':z[25],'other25':shp.union_all([o[i]for i in [2,3,6]])}
 res=[]
 for n,x,y in rows():
  tf=Transformer.from_crs(4326,f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',always_xy=True)
  dist={tag:signed(q,tf)for tag,q in curves.items()}
  res.append(dict(id=n,arc_km=closest(x,y)/1000,**dist,all_outside_2km=min(dist.values())>2,all_outside_5km=min(dist.values())>5))
 save('distances',res)
def envelope():
 refs=np.array([np.nan]+[float(r['reference_s'])for r in read('clock')])
 assert np.array_equal(np.arange(1,11),[float(r['case']) for r in read('clock')])
 out=[]
 for ep in ['hermite','linear']:
  base=cells(ep)
  def off(s):
   k,m,t,_,_=s
   return np.maximum(0,np.maximum(t[:,0]-refs[k],refs[k]-t[:,2]))
  for n,x,y in rows():
   for tail in ([0,120,2000,2120,5000,5120,10000,10120]if n in (671,674,1357)else [2000]):
    b,ok=necessary((x,y),ep,tail)
    sub=subset(base,ok&(b.max(1)<=1))
    widths=[];limit=np.inf
    for step in (10,5,2,1,.5,.25):
     if not len(sub[0]):break
     sel=[]
     for i in range(0,len(sub[0]),32):
      L,U,F,G=score((x,y),ep,subset(sub,slice(i,i+32)),tail,0,step,0,1,True)
      B=np.maximum(margins(L),-margins(U)).max((-1,-2))
      sel.append(np.maximum(B-1,freq(F,G)).min(-1))
     keep=np.concatenate(sel)<=0
     sub=subset(sub,keep)
     widths.append(str(sum(keep)))
     if not keep.any() or step==.25:break
     if keep.sum()>200:
      # Preserve the full time-sorted lower bound and refine only earliest 100.
      idx=np.argsort(off(sub),kind='stable')
      cutoff=off(sub)[idx[100]]
      limit=min(limit,cutoff)
      sub=subset(sub,idx[:100])
     sub=split(sub)
    tmin=off(sub).min(initial=np.inf)
    lower=min(tmin,limit)
    out.append(dict(id=n,ep=ep,tail_m=tail,lower_s=lower,pruned_from_s=limit,nearest_case=int(sub[0][off(sub).argmin()])if tmin<limit else '-',unresolved_counts='/'.join(widths)))
    print(ep,n,tail,lower,flush=True)
 save('bounds',out)
if __name__=='__main__':maps();envelope()
