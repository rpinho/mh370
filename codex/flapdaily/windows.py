from delta import *
def bounds(pos,neg):
 n=pos.shape[0];day=np.arange(n).reshape((n,)+(1,)*(pos.ndim-1))
 assert not (pos&neg).any()
 upper=np.where(pos,day,n).min(0)
 lower=np.where(neg,day,-1).max(0)+1
 contrad=(upper<lower)
 identified=(lower>=1)&(upper<n)&~contrad
 return lower,upper,contrad,identified
def synthetic():
 rng=np.random.default_rng(819)
 days=rng.integers(1,7,size=6000);x=np.arange(7)[:,None]
 m=x>=days;unknown=rng.uniform(size=m.shape)<.45
 lower,upper,contrad,identified=bounds(m&~unknown,~m&~unknown)
 assert np.all((days>=lower)&(days<=upper))and not contrad.any()
 assert np.all(identified==((upper<7)&(lower>0)))
 lo,hi,bad,ok=bounds(m,~m);assert np.array_equal(lo,days)and np.array_equal(hi,days)and ok.all()
 # Arbitrary purported negatives after positives are always rejected; shuffled monotonic nulls remain ambiguous.
 lo,hi,bad,ok=bounds(m[::-1],~m[::-1]);assert bad.all()and not ok.any()
 lo,hi,bad,ok=bounds(m&False,~m&False);assert not ok.any()
 save('synthetic_dates',[dict(total=len(days),bounded=identified.sum(),wrong_bound=((lower>days)|(upper<days)).sum(),single=(identified&(lower==upper)).sum(),reversed_rejected=len(days))])
def main():
 synthetic()
 A=np.load('official.npz');I=np.load('increments.npz')
 report=[];cells=[];features=[];arrays={}
 times=I['dates']
 masks=np.array([[A['through_'+str(t)+'_'+str(th)]if j!=4 else ja_mask(th)for j,t in enumerate(times)]for th in [85,90,95]])
 assert np.array_equal(masks[1]&~I['occluded'],I['visible_gray'])
 plans=[proj(sh.geometry.shape(f['geometry']))for f in json.loads(Path('assignments.geojson').read_text())['features']]
 for rad in [0,15,35,100]:
  Y=np.array([sh.intersects_xy(p.buffer(rad*1000),xxm,yym)for p in plans])
  pos=masks.all(0)&~Y
  neg=R&~np.array([grow(m,rad)for m in masks.any(0)&~Y])&~Y
  lower,upper,contrad,identified=bounds(pos,neg)
  for threshold in [1,2]:
   good=identified&(pos.sum(0)>=threshold)
   for name,reg in [('all',R),('south',R&(yy< -34.5))]:
    b=good&reg
    report.append(dict(rad=rad,n_required=threshold,region=name,seen=(pos.any(0)&reg).sum(),contradict=(contrad&reg).sum(),bounded=b.sum(),unique=(b&(upper==lower)).sum(),two=(b&(upper==lower+1)).sum(),mar31_apr1=(b&(lower==4)&(upper==5)).sum()))
   if rad==15 and threshold==2:
    arrays.update(lower=np.where(good,lower,-1),upper=np.where(good,upper,-1),contrad=contrad,gray=pos,clear=neg)
    for lo in range(1,7):
     for hi in range(lo,7):
      loc=good&(lower==lo)&(upper==hi)
      if not loc.any():continue
      p=geo(loc,np.array([[20,-1700.5],[-20,-640.5]]),0,0)
      assert np.array_equal(loc,sh.intersects_xy(p,xx,yy))
      props=dict(start=str(times[lo]),end=str(times[hi]),calendar='chart labels',kind='conditional first visible interval',aircraft_track=False,POD=None,cells=loc.sum().item(),km2=area(p),south_km2=area(p&sh.box(85,-41,100,-34.5)))
      cells.append(props);features.append(dict(type='Feature',geometry=sh.geometry.mapping(sh.orient_polygons(p)),properties=props))
 save('window_stress',report);save('windows',cells)
 np.savez_compressed('windows.npz',dates=times,region=R,lon=M['lon'],lat=M['lat'],**arrays)
 Path('windows.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features))+'\n')
if __name__=='__main__':main()
