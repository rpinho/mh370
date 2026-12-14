from source import *
import subprocess,datetime as dt
from zoneinfo import ZoneInfo
import scipy.ndimage as nd, shapely as sh
from pyproj import Geod,Transformer
from functools import lru_cache
import re
G=Geod(ellps='WGS84')
def area(p):return abs(G.geometry_area_perimeter(sh.orient_polygons(p.segmentize(.02)))[0])/1e6
def iou(p,q):return area(p&q)/area(p|q)
def fit(a,b):
 q=np.polyfit(a,b,1)
 err=max(abs(np.polyval(np.polyfit(np.delete(a,i),np.delete(b,i),1),a[i])-b[i])for i in range(len(a)))
 assert err<1
 return np.r_[q,err]
def mid(b):
 return np.array([np.mean(i)for i in np.split(b,np.flatnonzero(np.diff(b)>1)+1)])
def transform(axes,p):return (np.asarray(p)-axes[:,1])/axes[:,0]
axes={}
def calibration():
 for s,x in enumerate([0,495]):
  a=F[0].mean(-1)
  xt=mid(np.flatnonzero(np.median(a[513:521,48+x:525+x],0)<150)+48+x)
  yt=mid(np.flatnonzero(np.median(a[28:510,40+x:47+x],1)<150)+28)
  axes[s]=np.array([fit(np.arange(77,120),xt),fit(-np.arange(16,47),yt)])
 for j in [116,90]:
  black=img(j).max(-1)==0
  xs=np.arange(80,107,2)
  xt=np.array([int(round(29+17.344*(x-80)))for x in xs])
  xx=np.flatnonzero(black[590,:490]&black[29,:490])
  xt=np.array([xx[np.argmin(abs(xx-x))]for x in xt]); assert len(set(xt))==14
  yt=np.flatnonzero(black[31:588,32:34].any(1))+31
  axes[j]=np.array([fit(xs,xt),fit(-np.arange(19,46),yt)])
 for j,x,y,s in [(94,163.5,553.5,19.8625),(98,124,416,14.90)]:
  axes[j]=np.array([[s,x-80*s,0],[-s,y-40*s,0]])
 save('calibration',[dict(panel=j,axis=k,slope=s,intercept=b,tick_loo=err if j not in (94,98)else 'prior')for j,A in axes.items()for k,(s,b,err)in zip(['lon','lat'],A)])
def clean(m):
 A=np.ones((3,3),bool)
 q=nd.binary_fill_holes(nd.binary_closing(m,A))
 lab,_=nd.label(q,A)
 return (lab>0)&(np.bincount(lab.ravel())[lab]>=20)
def mask(rgb,t=0,M=None):
 r,g,b=rgb.astype(float).transpose(3,0,1,2)
 if M is None:m=(r>110+t)&(g>130)&(r>b-92+t*2/3)&(b>r-8)&(g>r-5)
 else:
  m=((.299*r+.587*g+.114*b)>139)&((.299*(r-M[:,:,0])+.587*(g-M[:,:,1])+.114*(b-M[:,:,2]))>36)
 return clean(m.sum(0)>=2)
def geo(m,ax,x0,y0):
 # Per-run compact polygonal mask. Native cells, no reprojection prior to polygonization.
 ys,xs=np.where(np.diff(np.pad(m.astype(int),((0,0),(1,1))),axis=1)!=0)
 x=(xs+x0-.5-ax[0,1])/ax[0,0]
 yh=(ys+y0-.5-ax[1,1])/ax[1,0]
 assert np.array_equal(ys[::2],ys[1::2])
 g=sh.union_all(sh.box(x[::2],(ys[::2]+y0+.5-ax[1,1])/ax[1,0],x[1::2],yh[::2]))
 assert g.is_valid and abs(g.area-m.sum()/abs(np.prod(ax[:,0])))<1e-7
 return g
def extract(i,j=1,t=0,lum=False,reg=(90,-36,106,-26)):
 ax=axes[j];x0,y0=(np.array([reg[0],reg[3]])*ax[:,0]+ax[:,1]).round().astype(int)
 x1,y1=(np.array([reg[2],reg[1]])*ax[:,0]+ax[:,1]).round().astype(int)
 assert y1<=512;frames=F[:,y0:y1,x0:x1]; M=np.median(frames[:27],axis=0)if lum else None
 b=mask(frames[i-1:i+3],t,M)
 return geo(b,ax,x0,y0),b
def controls():
 rng=np.random.default_rng(73370);A=[];yy,xx=np.mgrid[-27:28,-27:28]
 for i in range(2500):
  # Genuine particle/ocean backgrounds, independent positions and 5-16 pixel broad artificial strips
  a=rng.integers(0,25);x=rng.integers(687,810);y=rng.integers(191,287)
  f=F[a:a+4,y:y+55,x:x+55].astype(float)
  theta=rng.uniform(0,np.pi);u=xx*np.cos(theta)+yy*np.sin(theta);v=-xx*np.sin(theta)+yy*np.cos(theta)
  sig=(abs(u)<rng.integers(17,24))&(abs(v)<rng.uniform(2.5,8))
  nul=mask(f)
  mix=rng.uniform(.5,.75)
  f[:,sig,:]=(1-mix)*f[:,sig,:]+mix*rng.uniform([207,211,214],[235,239,245],3)
  f[:,:,rng.integers(15,42),:]=0
  v=mask(f);A.append([(nul&sig).sum()/sig.sum(),(v&sig).sum()/sig.sum(),(v&sig).sum()/(v|sig).sum()])
 rows=[]
 for name,vals in zip(['negative','positive','iou'],np.array(A).T):
  rows.append(dict(test=name,n=len(vals),mean=vals.mean(),above70=(vals>.7).mean(),minimum=min(vals),pct05=np.percentile(vals,5)))
 save('signals',rows);print(rows)
 assert rows[0]['above70']<.05 and rows[1]['above70']>.95
def official():
 assert 'Coordinated Universal Time (UTC) is used throughout this report' in op[17].get_text()
 txt=re.sub(r'\s','',op[36].get_text())
 assert op[32].get_text().count('No aviation search due to weather')==2
 assert 'daily search areas as black' in cs[21].get_text()
 assert 'digitising maps' in pdf.open('raw/nesterov.pdf')[8].get_text()
 ans=[]
 for i,(a,n,h,v)in enumerate([(298636,14,10,6),(274705,15,8,6),(251009,12,10,8),(164087,16,10,9),(223143,12,11,9),(236966,15,9,9),(283329,'15/10/4',9,9)]):
  day=dt.date(2014,3,28)+dt.timedelta(days=i)
  def UTC(zone):
   return dt.datetime.combine(day,dt.time(),tzinfo=ZoneInfo(zone)).astimezone(dt.UTC).isoformat()
  assert '16:00' in UTC('Australia/Perth')and '13:00' in UTC('Australia/Sydney')
  assert f'{a:,}{n}{h}{v}' in txt.split(day.strftime('%d-%b-%y').lstrip('0'))[1][:100]
  ans.append(dict(day=str(day),report_utc_start=UTC('UTC'),alt_perth_start=UTC('Australia/Perth'),alt_canberra_start=UTC('Australia/Sydney'),area='A'if i<5 else 'B'if i==5 else'B+F',km2=a,spacing_NM=n,aircraft=h,vessels=v))
 save('report',ans);return ans
def cumulative():
 r,g,b=img(98).transpose(2,0,1);Y,X=np.mgrid[297:360,296:424]
 m=(r[Y,X]>90)&(r[Y,X]+70>b[Y,X])&(r[Y,X]<212)&~((Y>=340)&(X<325))
 z=geo(m,axes[98],296,297)&box
 z=sh.union_all([p for p in sh.get_parts(z) if p.area>.02])
 assert abs(area(z)-130782)<2
 return z
box=sh.box(85,-41,100,-32)
P=Transformer.from_crs('EPSG:4326','+proj=aeqd +lat_0=-33 +lon_0=96 +datum=WGS84 +units=m',always_xy=True)
def proj(p):return sh.transform(p.segmentize(.02),P.transform,interleaved=False)
def evaluate():
 z=cumulative();r=official(); rows=[];shapes=[];features=[];checks=[]
 for k,i in enumerate(range(76,104,4)):
  day=r[k]['day'];p,m=extract(i);q,_=extract(i,0);g,_=extract(i,lum=True)
  shapes.append(p)
  U=proj(p);V=proj(q)
  attrs=dict(secondary_date=day,zero_based_frames=f'{i-1}-{i+2}',source='Nesterov 2018 S1 right panel',official_track=False,UTC_verified=False,POD=None,km2=area(p),clipped_km2=area(p&box),southmost=p.bounds[1])
  rows.append(dict(**attrs,ratio_report=area(p)/r[k]['km2'],confirmed_left_16km=(U&V.buffer(16000)).area/U.area,confirmed_right_16km=(V&U.buffer(16000)).area/V.area,iou_left=iou(p,q),iou_lum=iou(p,g),low_threshold=area(extract(i,t=-15)[0]),high_threshold=area(extract(i,t=15)[0]),fraction_of_box_subset_in_cumulative=area(p&z)/area(p&box)if area(p&box)else None))
  features.append(dict(type='Feature',geometry=sh.geometry.mapping(sh.orient_polygons(p.segmentize(.02))),properties=attrs))
  checks.append([area(p)/rec['km2']for rec in r[:6]])
 save('days',rows)
 Path('secondary.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features))+'\n')
 import itertools
 matches=[]
 for tol in [.05,.10,.20,.30,.50,.60,.80]:
  ok=[perm for perm in itertools.permutations(range(6))if all(abs(checks[a][b]-1)<=tol for a,b in enumerate(perm))]
  matches.append(dict(tolerance=tol,permutations=len(ok),calendar_order=tuple(range(6))in ok))
 save('matches',matches)
 w=sh.union_all(shapes[:6]);a=w&box
 save('union',[dict(area=area(a),prior=area(z),shared=area(a&z),iou=iou(a,z),prior_recovered=area(a&z)/area(z),inside_prior=area(a&z)/area(a))])
 m=[]
 for i,reg in [(36,(81,-46,95,-34)),(40,(81,-46,95,-34)),(60,(90,-46.5,100,-41)),(64,(90,-46.5,100,-41)),(68,(90,-46.5,100,-41)),(72,(90,-46.5,100,-41))]:
  p,_=extract(i,reg=reg)
  m.append(dict(frame=i,day=str(dt.date(2014,3,9)+dt.timedelta(days=i//4)),km2=area(p),official_weather=i in(64,72)))
 save('weather',m)
 return shapes
def decode():
 global F
 seq=subprocess.check_output(['ffmpeg','-v','error','-i','raw/S1.mp4','-vframes','105','-pix_fmt','rgb24','-f','rawvideo','-'])
 F=np.frombuffer(seq,'u1').reshape(-1,568,1022,3)
 calibration()
if __name__=='__main__':
 decode();controls();evaluate()
