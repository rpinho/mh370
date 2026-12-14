from PIL import Image
from pyproj import Geod
import numpy as np,hashlib,csv
from scipy.ndimage import label,binary_erosion,binary_dilation
from scipy.interpolate import interp1d
g=Geod(ellps='WGS84')
# Integral of the ellipsoid surface element in geodetic coordinates.
def F(lat):
 u=np.sin(np.deg2rad(lat));e=np.sqrt(g.es)
 return (u/(1-(e*u)**2)+np.arctanh(e*u)/e)*.5*g.a**2*(1-g.es)*1.e-6
def area(top,btm,width):return np.abs(F(top)-F(btm))*np.deg2rad(width)
def classify(z,minimum,degree):
 # hue on an opponent-color wheel, independent of common-mode lightness
 r,g,b=np.moveaxis(z.astype(float),-1,0)
 angle=np.rad2deg(np.arctan2(np.sqrt(3)*(g-b),2*r-g-b))
 sat=np.ptp(z.astype(float),axis=-1)
 out=np.zeros(angle.shape,int)
 R,G,B=np.array([[112.,0,77],[43,169,228],[114,169,26]]).T
 for i,ref in enumerate(np.rad2deg(np.arctan2(np.sqrt(3)*(G-B),2*R-G-B))):
  out[(sat>=minimum)&(abs((angle-ref+180)%360-180)<=degree)]=i+1
 return out
def control():
 rng=np.random.default_rng(101)
 n=4096
 y=rng.uniform(-41,-31,n);w=rng.uniform(.0003,.02,n);dy=rng.uniform(.0003,.02,n)
 truth=np.array([abs(g.polygon_area_perimeter([0,b,b,0],[a,a,a+c,a+c])[0])*1.e-6 for a,b,c in zip(y,w,dy)])
 pred=area(y,y+dy,w);err=abs(pred/truth-1)
 neg=(abs(rng.permutation(pred)/truth-1)<1.e-6).sum()
 assert max(err)<1.e-7 and neg<7
 ids=rng.integers(0,3,n)
 rgb=np.array([[112.,0,77],[43,169,228],[114,169,26]])[ids]+rng.normal(0,3,(n,3))
 blank=rng.integers(20,230,(n,1))+rng.normal(0,3,(n,3))
 for threshold,angle in [(50,22),(32,28),(76,16)]:
  assert list(classify(np.array([[112,0,77],[43,169,228],[114,169,26]]),threshold,angle))==[1,2,3]
  assert (classify(rgb,threshold,angle)==ids+1).sum()>4085
  assert not classify(blank,threshold,angle).any()
 print('geodesic worst',max(err),'scrambled',neg,'colors',n)
def net():
 q=np.load('auv.npz')
 left,top,dx,dy=q['grid']
 j,a,b=q['ranges'].astype(int).T
 assert np.all(b>a)
 order=np.lexsort((a,j))
 assert not np.any((np.diff(j[order])==0)&(a[order][1:]<b[order][:-1]))
 A=area(top-j*dy,top-(j+1)*dy,dx)*(b-a)
 print('GA 8x positive-display area',A.sum())
 return A.sum()
def test():
 control();ga=net()
 assert hashlib.sha256(open('fig65.jpg','rb').read()).hexdigest()=='44478b606fd1cacab7df07720c3be40eb42664f60b27d19f1693bda9b67c4672'
 a=np.asarray(Image.open('fig65.jpg'))
 ticks=[109,252,398,547,701];x=[110,230,350,470,590,710,829]
 fit=interp1d(ticks,[-32,-34,-36,-38,-40],fill_value='extrapolate')
 edges=fit(np.arange(772)-.5);dx=12/(x[-1]-x[0])
 rows=area(edges[1:],edges[:-1],dx)
 # Local parallel lengths × meridian lengths
 yc=np.deg2rad(.5*(edges[1:]+edges[:-1]));d=1-g.es*np.sin(yc)**2
 approx=g.a**2*(1-g.es)*np.cos(yc)/d**2*np.deg2rad(dx)*np.deg2rad(-np.diff(edges))*1e-6
 assert abs(approx/rows-1).max()<1.e-7
 # Alternative Mercator
 b=np.polyfit(ticks,np.arcsinh(np.tan(np.deg2rad(np.arange(-32,-41,-2)))),1)
 alt=np.rad2deg(np.arctan(np.sinh(np.polyval(b,np.arange(772)-.5))))
 other=area(alt[1:],alt[:-1],np.polyfit(x,np.arange(86,99,2),1)[0])
 X,Y=np.meshgrid(np.arange(886),np.arange(771))
 survey=(Y+.795*X>610)&(Y+.795*X<850)&(Y<741)&(X>43)&(X<720)
 table=[]
 for cut,theta in [(50,22),(32,28),(76,16)]:
  c=classify(a,cut,theta);c[~survey]=0
  masks=[]
  for i in range(3):
   lab,n=label(c==i+1,structure=np.ones((3,3)))
   masks.append((lab>0)&(np.bincount(lab.ravel())[lab]>=3))
  for name,m,L in list(zip(['Equator','Supporter','Harmony'],masks,[5234,5491,7431]))+[('pair',masks[1]|masks[2],12922),('all',c>0,18156),('union',np.any(masks,axis=0),18156)]:
   def extent(q,w=rows):return np.sum(q.sum(axis=1)*w)
   base=extent(m)
   table.append([cut,theta,name,int(m.sum()),base,extent(m,other),extent(binary_erosion(m)),extent(binary_dilation(m)),base/L,base/ga])
   print(cut,name,round(base),round(base/L,2),round(base/ga,2))
 with open('area.csv','w')as file:
  w=csv.writer(file);w.writerow('min_span angle_deg class pixels km2 mercator_km2 eroded_km2 dilated_km2 implied_width_km ratio_to_overview'.split());w.writerows(table)
if __name__=='__main__':test()
