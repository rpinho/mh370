import sys
from stream import *
from scipy.interpolate import RegularGridInterpolator as RGI
from pyproj import Geod
sys.path.insert(0,'../../flaparrival/src')
from pack import parse,start
G=Geod(ellps='WGS84')
def bran():
 vals=[]
 for m,folder in [('06','flapnative'),('07','flaparrival')]:
  comps=[]
  for var in 'uv':
   n=var+'2015'+m
   t,u,y,x=parse(n,Path('../../'+folder+'/validated',n).read_bytes())
   comps.append(u[:,250:300,220:290])
  vals.append(np.stack(comps,axis=-1))
 a=np.concatenate(vals)
 assert np.array_equal(a[...,0]==-32768,a[...,1]==-32768)
 data=a*.0003051851;data[a==-32768]=np.nan
 assert np.nanmax(abs(data))<5
 def sample(ds,step):
  i=np.r_[np.arange(0,30,step),np.arange(30,61,step)]
  # anchor on 30E, -48N grid
  return RGI((i+.5,y[252:300:ds],x[220:290:ds]),data[i,2::ds,::ds])
 return {'BRAN':sample(1,1),'BRAN_sparse':sample(4,3)}
def hycom():
 dep,y,x,t,a,b,c,d,e,f=axes()
 assert 'hours since 2000-01-01' in Path('data/meta').read_text()
 A=[]
 for i in range(a,b,80):
  j=min(i+80,b)
  h,buf=Path('data/hy'+str(i)).read_bytes().split(b'Data:\n',1)
  assert h.index(b'Int16 water_u')<h.index(b'Int16 water_v')
  u=np.frombuffer(buf,'>i4').reshape(2,-1)
  assert (u[:,:2]==3*(j-i)*(d-c+1)*(f-e+1)).all()
  v=u[:,2:].reshape(2,j-i,3,d-c+1,f-e+1).astype(float)
  v[v==-30000]=np.nan
  A.append(np.moveaxis(v,0,-1))
 data=np.concatenate(A)*.001
 assert np.nanmax(abs(data))<5 and np.all(dep[:3]==[0,2,4])
 return {'HYCOM'+str(k):RGI((t[a:b],y[c:d+1],x[e:f+1]),data[:,k//2])for k in [0,2,4]}
def norm(x):return np.linalg.norm(x,axis=-1)
def run():
 rows=list(csv.DictReader(open('episodes.csv')))
 assert [int(i['cycle'])for i in rows]==list(range(25,30))
 def col(k):return np.array([float(i[k])for i in rows])
 t=np.array([(dt.datetime.fromisoformat(i['start'])-origin).total_seconds()/86400 for i in rows])
 dt0=col('dt_s');mid=t+.5*dt0/86400
 xx,yy=col('x0'),col('y0')
 az,_,d=G.inv(xx,yy,col('x1'),col('y1'))
 assert np.max(abs(d-col('net_m')))<.02
 obs=np.c_[np.sin(np.deg2rad(az)),np.cos(np.deg2rad(az))]*d[:,None]/dt0[:,None]
 assert np.max(abs(obs-np.c_[col('east_ms'),col('north_ms')]))<.0001
 checks=list(csv.reader(open('positions.csv')))
 for i,row in enumerate(rows):
  for typ in 'DR':
   rr=[p for p in checks if p[0]=='1901793_'+typ+'traj.nc'and p[2]==row['cycle']]
   assert len(rr)==2 and all(p[-4:]==['703','1','1','G'] for p in rr)
   for j,r in enumerate(rr):
    assert float(r[4])==float(row['x'+str(j)]) and float(r[5])==float(row['y'+str(j)])
    assert abs((dt.datetime.fromisoformat(r[3])-dt.datetime.fromisoformat(row[['start','end'][j]])).total_seconds())<6
 models=bran()
 if '--bran' not in sys.argv:models.update(hycom())
 rng=np.random.default_rng(8127)
 delta=np.arange(-5,6)
 result=[];detail=[];shift=[]
 for name,fn in models.items():
  pred=np.stack([fn(np.c_[mid+k,yy,xx])for k in delta])
  m=np.isfinite(pred).all(axis=(0,2))
  err=norm(pred-obs)
  print(name,m,err[5].round(3),norm(obs).round(3))
  for i in range(len(rows)):
   detail.append([name,25+i,dt0[i],d[i],*obs[i],*pred[5,i],err[5,i],err[5,i]*dt0[i]])
  if not m.any():continue
  Q=err[:,m].mean(1)
  for k,q in zip(delta,Q):shift.append([name,k,m.sum(),q])
  base=norm(obs[m]).mean();point=pred[5,m]
  for scale in (0,5,15,30,60):
   noise=rng.normal(size=(8192,2,m.sum(),2))*scale
   temp=obs[m]+np.diff(noise,axis=1)[:,0]/dt0[m,None]
   score=norm(temp-point).mean(1)-norm(temp).mean(1)
   result.append([name,m.sum(),scale,Q[5],base,(err[5,m]*dt0[m]).mean(),d[m].mean(),sum(err[5,m]<norm(obs[m])),sum(np.delete(Q,5)<=Q[5]),np.median(np.delete(Q,5)),np.mean(score<0),*np.quantile(score,[.025,.975])])
 for tag,fields,data in [('summary','model n sd mae stationary mean_err_m mean_path_m beats_stationary shifts_as_good median_shift fraction_better lo hi',result),('detail','model cycle seconds observed_m obs_E obs_N model_E model_N err err_m',detail),('shift','model shift n mae',shift)]:
  with open(tag+'.csv','w')as f:
   w=csv.writer(f,lineterminator='\n');w.writerow(fields.split());w.writerows(data)
if __name__=='__main__':run()
