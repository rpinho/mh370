from source import *
from scipy.spatial import cKDTree
def fit(tick,geo):
 xy=[];resid=[]
 for i in range(len(tick)):
  x=np.delete(tick,i);y=np.delete(geo,i)
  p=np.polyfit(y,x,1)
  resid.append(abs(np.polyval(p,geo[i])-tick[i]))
 full=np.polyfit(geo,tick,1)
 return full,max(resid)
def run():
 rows=[];meta=[]
 for j,name in [(116,'low'),(90,'high')]:
  z=img(j).astype(int);k=z.max(-1)==0
  x=np.flatnonzero(k[23,509:])+509
  y=np.flatnonzero(k[120:531,951:960].any(1))+120
  assert len(x)==14 and len(y)==21
  X,xerr=fit(x,np.arange(80,107,2));Y,yerr=fit(y,-np.arange(23,44))
  assert xerr<1.2 and yerr<1.2
  palette=z[71,545:856]
  assert len(np.unique(palette,axis=0))==64
  colors={}
  for i,c in enumerate(palette):colors.setdefault(tuple(c),[]).append(i*100/310)
  ref=cKDTree(z[72,545:856])
  assert np.array_equal(z[71,545:856],z[72,545:856])
  support=[]
  for v in range(302,513):
   lat=(v-Y[1])/Y[0]
   if lat< -41 or lat> -32:continue
   for u in range(591,864):
    lon=(u-X[1])/X[0]
    if lon<85 or lon>100:continue
    rgb=z[v,u];q=colors.get(tuple(rgb))
    if not q:continue
    mid=np.mean(q)
    dist,index=ref.query(rgb)
    assert dist==0 and abs(mid-index*100/310)<=1.6
    rows.append(dict(model=name,x=u,y=v,lon=lon,lat=lat,legend_low=min(q),legend_mid=mid,legend_high=max(q)))
    support.append(mid)
  meta.append(dict(model=name,x_slope=X[0],x_offset=X[1],y_slope=Y[0],y_offset=Y[1],x_loo_px=xerr,y_loo_px=yerr,palette_count=len(colors),picked=len(support),maximum_halfbin=max(np.ptp(v)for v in colors.values())/2))
 save('model_origin_pixels',rows);save('model_axis',meta)
if __name__=='__main__':run()
