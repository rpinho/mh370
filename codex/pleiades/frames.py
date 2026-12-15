"""Register embedded GA Figs 5–8 by printed marker centers. Native JPEG pixels, origin at upper-left pixel center."""
import csv,json,numpy as np,pyproj
from pathlib import Path
from collections import Counter
from shapely.geometry import Polygon,Point,mapping
G=pyproj.Geod(ellps='WGS84')
# Pixel centers digitized at native scale. Omit labels obscured by white chips or other symbols.
marks=[
{1:(245,178),2:(235,264),3:(247,211),4:(263,211),5:(309,59),6:(332,181),7:(411,245),8:(404,400),9:(485,240),10:(501,247),11:(334,168)},
{1:(609,186),2:(645,210),3:(305,382),4:(273,671),5:(113,357),6:(109,334),7:(173,68),8:(156,769),9:(148,764),10:(291,478),11:(197,109),12:(229,411)},
{1:(386,7),2:(67,72),3:(493,270),4:(521,268),5:(465,55),6:(476,388),7:(233,538),8:(599,489),9:(525,625),10:(376,680),11:(357,694)},
{1:(43,12),6:(507,190),7:(429,165),8:(504,216),12:(73,289),14:(126,284),15:(222,277),16:(255,279),17:(274,346),19:(283,360),20:(255,401),21:(243,449),22:(216,453),26:(280,513),27:(235,529),28:(197,517),29:(358,565),30:(120,563),31:(151,647),32:(548,604),33:(687,725),34:(658,738),35:(653,745),36:(154,701)}]
corners=[[(4,35),(675,0),(675,827),(2,858)],[(0,25),(674,0),(674,774),(0,793)],[(2,0),(706,2),(707,856),(1,853)],[(5,5),(721,27),(722,858),(4,831)]]
def mat(uv,affine=False):
 p=np.asarray(uv,float);M=np.ones((len(p),3 if affine else 2))
 if affine:
  M[:,1:]=p
  return M,M
 return np.c_[M[:,0],p[:,0]],np.c_[M[:,0],p[:,1]]
def fit(uv,ll,cu,affine=False):
 out=[]
 for j,(A,B) in enumerate(zip(mat(uv,affine),mat(cu,affine))):out.append(B@np.linalg.lstsq(A,ll[:,j],rcond=None)[0])
 return np.array(out).T
def dist(p,q):
 return G.inv(*np.array(p).T,*np.array(q).T)[2]
def save(path,rows):
 with open(path,'w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def main():
 objects=list(csv.DictReader(open('objects.csv')))
 ll={(int(r['scene']),int(r['point'])):(float(r['lon']),float(r['lat'])) for r in objects}
 frames=[];obs=[];geo=[]
 for k,(ctrl,c) in enumerate(zip(marks,corners),1):
  ids=np.array(list(ctrl));uv=np.array(list(ctrl.values()));q=np.array([ll[k,i] for i in ids])
  pred=fit(uv,q,uv);cp=fit(uv,q,c)
  err=dist(pred,q);spread=max(dist(cp,fit(uv,q,c,True)))
  loo=[];corner=[]
  for i in range(len(ids)):
   keep=np.arange(len(ids))!=i
   loo.append(dist(fit(uv[keep],q[keep],uv[[i]]),q[[i]])[0])
   corner.append(max(dist(cp,fit(uv[keep],q[keep],c))))
   obs.append(dict(scene=k,point=ids[i],px=uv[i,0],py=uv[i,1],residual_m=round(err[i],2),loo_m=round(loo[-1],2)))
  pol=Polygon(cp)
  area=abs(G.geometry_area_perimeter(pol)[0])/1e6
  num=sum(pol.covers(Point(*v)) for (s,i),v in ll.items() if s==k)
  out=dict(scene=k,figure=k+4,printed_page=[13,14,16,17][k-1],n_control=len(uv),points_inside=num,area_km2=round(area,1),rms_m=round(float(np.mean(err**2)**.5),1),max_loo_m=round(max(loo),1),max_loo_corner_shift_m=round(max(corner),1),max_affine_corner_shift_m=round(spread,1))
  for tag,pos in zip(['NW','NE','SE','SW'],cp):
   for j,col in enumerate(['lon','lat']):out[tag+'_'+col]=round(pos[j],6)
  print(out)
  print('fit >100m',[(i,round(e)) for i,e in zip(ids,err) if e>100])
  frames.append(out)
  geo.append(dict(type='Feature',geometry=mapping(pol),properties=dict(scene=k,estimated=True,figure=k+4)))
 save('footprints.csv',frames);save('controls.csv',obs)
 Path('footprints.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=geo),indent=1))
if __name__=='__main__':main()
