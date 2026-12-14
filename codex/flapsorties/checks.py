from maps import *
from dated import interval
from model import fit
import datetime
def get(n):return list(csv.DictReader(open(n+'.csv')))
def run():
 assert len(op)==440 and len(cs)==26 and 'The Operational Search for MH370'in op.metadata['title']
 assert 'EP172633'in cs[0].get_text()
 for i,indices in [(31,[78,79]),(33,[84]),(36,[94]),(37,[98]),(44,[116])]:
  assert [r[0]for r in op[i-1].get_images()]==indices
 assert len(get('daily'))==42 and get('daily')[10]['date']=='2014-03-28'
 assert [r['date']for r in get('daily')if r['area_km2']=='0']==['2014-03-25','2014-03-27','2014-04-27']
 assert all(float(r['Jaccard'])>.8 for r in get('masks'))
 assert float(get('registration')[1]['p95_px'])>4
 assert all(float(r['p95px'])<4 and float(r['rms_km'])<20 and int(r['n'])>=10 for r in get('bidirectional'))
 # Tick agreement measured against local darkness, independently of registration templates
 rows=[]
 for j in [78,79,84,94,98,75,89]:
  z=img(j).mean(2)
  if j in [75,89]:
   x= np.array([30,187,345,502,660,817]);y=np.array([38,195,353,510])+(52.5 if j==89 else 0)
   lon=np.arange(80,131,10);lat=np.arange(-10,-41,-10)
   edge=0 if j==75 else 16
   assert min(np.max(z[edge:edge+4,i-2:i+3]) for i in x)>110
   assert min(np.max(z[int(i)-2:int(i)+3,edge:edge+4])for i in y)>110
  else:
   if j in [78,79,84]:lat=np.array([-40])
   else:lat=np.array([-20,-40])
   lon=np.array([80,100,120])
   px=np.array([ll(j,[p,-40])[0]for p in lon]);py=np.array([ll(j,[80,p])[1]for p in lat])
   ref=z[100:107].mean(0)if j==98 else z[133:141].mean(0)
   refy=z[:,30:39].mean(1)if j==98 else z[:,39:50].mean(1)
   x=np.array([np.argmin(ref[round(i)-3:round(i)+4])+round(i)-3 for i in px])
   y=np.array([np.argmin(refy[round(i)-3:round(i)+4])+round(i)-3 for i in py])
  yerr=max(abs([ll(j,[80,b])[1]for b in lat]-y))
  xerr=max(abs([ll(j,[b,-40])[0]for b in lon]-x))
  assert max(xerr,yerr)<1.5
  merc=lambda th: np.rad2deg(np.arcsinh(np.tan(np.deg2rad(th))))
  err_merc=max(abs(G[j][1]-G[j][-1]*(merc(40)-merc(-lat))-y))
  if len(lat)>1:assert 20<err_merc<100
  rows.append(dict(xref=j,nlon=len(lon),nlat=len(lat),worst_px_lon=xerr,worst_px_lat=yerr,mercator_worst_lat_px=err_merc))
 save('ticks',rows)
 z=np.load('footprints.npz')
 assert (np.diff(z['lon'])>0).all() and (np.diff(z['lat'])<0).all()
 for k in [11,12,17]:
  labels=[z['fig%d_%+d'%(k,b)]for b in [-100,-35,0,35,100]]
  assert all(np.all(a<=b)for a,b in zip(labels,labels[1:]))
 assert len(get('model_origin_pixels'))==14334
 for k in get('model_axis'):assert float(k['x_loo_px'])<1 and float(k['y_loo_px'])<1
 assert abs(interval(90).bounds[-1]+32)<1e-8
if __name__=='__main__':run()
