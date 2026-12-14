from daily import *
import daily as d
def challenge():
 decode()
 # Temporal check of all manually read dates. Repeat frames coding noise versus cross-day differences.
 datepix=d.F[75:103,483:504,66:132].astype(float).reshape(7,4,-1)
 dist=np.mean((datepix[:,None]-datepix[:,:1][:,None].swapaxes(0,1))**2,-1)
 assert np.array_equal(np.argmin(dist,axis=1),np.repeat(np.arange(7)[:,None],4,axis=1))
 assert np.all(np.array([r['day']for r in official()])==['2014-03-28','2014-03-29','2014-03-30','2014-03-31','2014-04-01','2014-04-02','2014-04-03'])
 # Alternate extraction pipelines and zones
 data=np.load('nominal.npz')
 xx,yy=np.meshgrid(data['lon'],data['lat']);C=data['official_interval_only'];T=C&(yy< -34.5)
 rows=[]
 for panel,t,luminance in [(1,0,False),(0,0,False),(1,-15,False),(1,15,False),(1,0,True)]:
  poly=[extract(i,panel,t,luminance)[0]for i in range(76,100,4)]
  B=np.array([sh.intersects_xy(g,xx,yy)for g in poly])
  if (panel,t,luminance)==(1,0,False):assert np.array_equal(B,data['mask'][:,2])
  D=B.any(0)
  rows.append(dict(panel=panel,t=t,lum=luminance,cell_iou=(C&D).sum()/(C|D).sum(),southern_cells=T.sum(),april_1=(B[4]&T).sum(),rest=(np.delete(B,4,axis=0)&T).sum(),exclusive=(T&(B.sum(0)==1)&B[4]).sum()))
 save('challenge',rows)
 # Area-weighted check independent of Geod using a local equal area projection with densification.
 proj=Transformer.from_crs('EPSG:4326','+proj=laea +lat_0=-33 +lon_0=96 +datum=WGS84 +units=m',always_xy=True)
 for p in [cumulative()]+[extract(i)[0]for i in range(76,100,4)]:
  m=sh.transform(p.segmentize(.01),proj.transform,interleaved=False)
  assert abs(m.area/1e6-area(p))<.05
 assert all(x['rest']==0 for x in rows)
 # Label non-identifiability: all 720 permutations of the six days give identical cumulative support.
 import itertools
 base=data['mask'][:,2]
 counts=[0]*6
 for p in itertools.permutations(range(6)):
  assert np.array_equal(base[list(p)].any(0),base.any(0))
  counts[p.index(4)]+=1
 assert counts==[120]*6
if __name__=='__main__':challenge()
