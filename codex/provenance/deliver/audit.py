"""Recalculate point and area tests and source-label visibility. Coordinate arrays registered at cell centres."""
from history import *
import pyproj,csv
g=pyproj.Geod(ellps='WGS84')
def distance(x,y):
 return g.inv(np.full_like(X,x),np.full_like(Y,y),X,Y)[2]/1000
def table(f,rows):
 with open(f,'w',newline='') as h:
  w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def median(a):return round(float(np.nanmedian(a)),2)
changed=(H!=11)&(T==11)
inherited=(H==11)&(T==11)
def run():
 for k in ('G25','G26','T19','T26','S24','S27','B27'):
  q=np.load(k+'.npz')
  assert np.array_equal(q['lon'],lon) and np.array_equal(q['lat'],lat) and q['z'].shape==X.shape
 print('Grid',X.shape,'total',X.size,'inside Site 1',oi.sum())
 print('New multibeam',changed.sum(),'inside',np.sum(changed&oi),'lost multibeam',np.sum((H==11)&(T!=11)))
 print('Regional only proxy',add.sum(),'inside',np.sum(add&oi),'Phase 1 adjacent',np.sum(add&ok))
 print('Current multibeam within coarse Phase 1',np.sum((T==11)&ok),'of',np.sum(T==11))
 print('Changed depths',np.sum(G!=V),'multibeam stable with changes',np.sum(inherited&(G!=V)),'of',inherited.sum())
 print('Changed depths median absolute',median(abs(G[inherited]-V[inherited])))
 print('No Phase 1 within one kilometre',np.sum((T==11)&(gap>1)))
 # Historical data sources corroborate regional provenance. These two edition tests must stay separate.
 assert X.size==259200 and oi.sum()==41725
 assert changed.sum()==586 and (changed&oi).sum()==0
 h=[]
 for a in (11,40,44):
  for b in (11,40,44):
   m=(H==a)&(T==b)
   h.append(dict(TID19=a,TID26=b,total=m.sum(),in_site1=(m&oi).sum(),near_phase1=(m&ok).sum(),depth_change_25_26=(m&(G!=V)).sum()))
 table('transition.csv',h)
 p=[]
 for k,(x,y) in loc.items():
  r=distance(x,y);u=np.unravel_index(np.argmin(r),r.shape)
  for rad in (1,3,5):
   m=r<=rad
   if rad==3:
    assert np.all(inherited[m]) and np.all(mask[m]) and np.all(ok[m])
    assert np.all(S[m]==10118) and np.all(O[m]==10118)
   p.append(dict(site=k,lon=x,lat=y,grid_lon=round(X[u],6),grid_lat=round(Y[u],6),offset_m=round(r[u]*1000),radius_km=rad,n=m.sum(),mb19=(m&(H==11)).sum(),mb26=(m&(T==11)).sum(),phase1SI46=(m&mask).sum(),phase1near=(m&ok).sum(),v24_10118=(m&(O==10118)).sum(),v27_10118=(m&(S==10118)).sum(),new_nearest_km=round(float(r[changed].min()),2),depth25_m=-int(V[u]),depth26_m=-int(G[u]),phase1nearest_m=round(float(-ga[u]),1),delta25to26_median_abs_m=median(abs(V[m]-G[m])),vsGAmean_median_abs_m=median(abs(mean[m]-G[m])),vsB27_median_abs_m=median(abs(B[m]-G[m])),depth_changed=(m&(G!=V)).sum()))
 table('sites.csv',p)
 # A deliberately idealised source replaces all pre-existing data with multibeam across a survey box.
 # Type change is visible only where the previous type differed.
 test=T.copy();test[oi]=11
 print('Idealised type-only sensitivity inside 2019 Site 1 subset',np.sum((H!=test)&oi),'of',oi.sum())
 assert np.sum((H!=test)&oi)==1473
 for k in loc:
  r=distance(*loc[k]);m=r<3;assert (H[m]==11).all() and (T[m]==11).all()
 # Evolution of two largest 8-connected patches. They touch the eastern/southern cutout boundary.
 labs,n=nd.label(changed,np.ones((3,3)))
 out=[]
 for j in np.argsort(np.bincount(labs.ravel()))[::-1][1:4]:
  m=labs==j; assert not m[72:].any()
  row=dict(n=m.sum(),lon0=round(X[m].min(),5),lon1=round(X[m].max(),5),lat0=round(Y[m].min(),5),lat1=round(Y[m].max(),5),in_site1=np.sum(oi&m))
  for k in ('T20','T22','T25'):
   q=np.load(k+'_southern.npz')
   assert np.array_equal(q['lat'],lat[:72]) and np.array_equal(q['lon'],lon)
   row[k+'_mb']=np.sum(q['z'][m[:72]]==11)
  print('Cluster',row)
  out.append(row)
 table('clusters.csv',out)
if __name__=='__main__':run()
