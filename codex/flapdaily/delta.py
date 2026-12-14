from archived import *
import daily
from zoneinfo import ZoneInfo
from capture import url
polys=[[(315,212),(372,212),(372,310),(315,310)],[(313,228),(367,211),(393,296),(338,312)],[(306,232),(357,215),(382,300),(331,315)],[(289,230),(345,230),(345,316),(289,316)],[(262,284),(304,220),(349,249),(308,313)],[(367,214),(445,208),(454,256),(372,267)],[(342,211),(428,211),(430,259),(344,259)]]
M=np.load('nominal.npz');xx,yy=np.meshgrid(M['lon'],M['lat']);S=M['official_interval_only'];R=(xx>=90)&(yy>-36)&(xx<100)
xxm,yym=P.transform(xx,yy)
def jgrid():
 a=np.array(Image.open('raw/mr_001-6.jpg').convert('RGB'))
 assert a.shape==(555,793,3)
 x=fit(np.array([80,100,120]),np.array([95.,374,653.5]))
 y=np.polyfit([-20,-40],[94.5,374],1)
 assert abs(y[0]/x[0]+1)<.005
 return a,np.array([x[:2],y])
def jred():
 a,ax=jgrid()
 y=yy*ax[1,0]+ax[1,1];x=xx*ax[0,0]+ax[0,1]
 return np.array([nd.map_coordinates(c.astype(float),[y,x],order=1)for c in a.transpose(2,0,1)]),x,y
def ja_mask(t):
 (r,g,b),x,y=jred();v=R&(r>t)&(r+70>b)&(r<212)
 L,n=nd.label(v,np.ones((3,3)))
 return v&(np.bincount(L.ravel())[L]>8)
def grow(m,rad):return nd.distance_transform_edt(~m,sampling=[5.55,4.55])<=rad if m.any()else m
def main():
 dates=[(dt.date(2014,3,27)+dt.timedelta(i)).isoformat()for i in range(7)]
 A=np.load('official.npz');s=[];rows=[];daily=[];geos=[]
 for j,dt0 in enumerate(dates):
  d=dt.date.fromisoformat(dt0)+dt.timedelta(days=1)
  if j==4:ax=jgrid()[1]
  else:
   f=Path('raw/'+d.strftime('%Y_%m_%d')+'_cumulative_search_handout.pdf')
   doc,ax,a,dx,dy=read(f);ax=ax.copy();ax[:,1]+=.5;ax/=3
  p=sh.Polygon(transform(ax,polys[j]))
  geos.append(dict(type='Feature',geometry=sh.geometry.mapping(sh.orient_polygons(p)),properties=dict(day=d.isoformat(),role='planned only',approximate=True,area_km2=area(p))))
  q=proj(p)
  print(j,d,p.bounds,area(p))
  s.append(q)
 Path('assignments.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=geos))+'\n')
 for th in [85,90,95]:
  raw=np.array([A['through_'+v+'_'+str(th)]if j!=4 else ja_mask(th)for j,v in enumerate(dates)])
  for rad in [0,15,35,100]:
   Y=np.array([sh.intersects_xy(p.buffer(rad*1000),xxm,yym)for p in s])
   B=raw&~Y
   added=[];removed=[]
   for i in range(1,7):
    safe=R&~Y[i]&~Y[i-1]
    diff=B[i]&safe&~grow(B[i-1],rad)
    rm=B[i-1]&safe&~grow(B[i],rad)
    added.append(diff);removed.append(rm)
    rows.append(dict(end=dates[i],threshold=th,radius=rad,visible=B[i].sum(),new=diff.sum(),removed=rm.sum(),south34_5=(B[i]&(yy< -34.5)).sum(),new_south34_5=(diff&(yy< -34.5)).sum(),in_S1=(diff&M['mask'][i-1,2]).sum(),in_S1plus35=(diff&M['mask'][i-1,3]).sum()))
   if th==90 and rad==15:
    np.savez_compressed('increments.npz',lon=M['lon'],lat=M['lat'],dates=np.array(dates),region=R,occluded=Y,visible_gray=B,new=np.array(added),lost=np.array(removed))
   # Two-day bound ignoring Apr1 plan.
   diff=B[5]&~Y[3]&~grow(B[3],rad)&(yy< -34.5)
   daily.append(dict(rad=rad,threshold=th,south_early=(B[3]&(yy< -34.5)).sum(),south_new=diff.sum(),same_late=(diff&B[6]).sum(),inside_april1_plan=(diff&Y[4]).sum(),not_hidden=(diff&~Y[4]).sum()))
 save('increments',rows);save('twoday',daily)
 src1=Path('raw/mr001.html').read_text();src2=Path('raw/mr002.html').read_text();src3=Path('raw/mr003.html').read_text()
 assert 'mr_001-6.jpg'in src1 and '120,000' in src1 and 'low visibility'in src1
 assert '221,000'in src2 and '6am WST'in src2 and 'communications relay'in src2
 assert '237,000'in src3 and '10 kilometres'in src3
 assert dt.datetime(2014,4,2,6,tzinfo=ZoneInfo('Australia/Perth')).astimezone(dt.UTC).isoformat()=='2014-04-01T22:00:00+00:00'
if __name__=='__main__':main()
