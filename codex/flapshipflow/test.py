from transect_data import *
import sys,csv,datetime as dt,hashlib,numpy as np
from pyproj import Geod
from scipy.interpolate import RegularGridInterpolator as RGI
def save(title,names,rows):
 with open(title+'.csv','w')as f:
  o=csv.writer(f,lineterminator='\n');o.writerow(names.split());o.writerows(rows)
def load(name):
 p=Path('data')/name
 header,b=p.read_bytes().split(b'Data:\n',1)
 assert ('Int16 '+name[0]+'[').encode()in header
 m=int(name[1:3]);nz=1 if name[-1]=='0'else 2
 j=0;out=[]
 for k in ['>i4','>f8','>f8','>f8','>f8']:
  a,c=np.frombuffer(b,'>i4',2,j);j+=8;assert a==c and a>0
  x=np.frombuffer(b,k,a,j);j+=x.nbytes;out.append(x)
 f,t,depth,y,x=out
 assert j==len(b)and f.min()>=-32768 and f.max()<=32767
 assert depth.tolist()==([2.5]if nz==1 else [48.45497512817383,56.7180061340332])
 assert np.allclose(y,np.arange(121)*.1-27,atol=.00001,rtol=0)
 assert np.allclose(x,np.arange(121)*.1+46,atol=.00001,rtol=0)
 assert np.array_equal(t,np.arange(30 if m==11 else 31)+.5+(dt.date(2014,m,1)-dt.date(1979,1,1)).days)
 return f.reshape(-1,nz,121,121)
def field():
 save('sources','name url sha256',[(n,url,hashlib.sha256((Path('data')/n).read_bytes()).hexdigest())for n,url in pairs()])
 data=np.stack([np.concatenate([np.concatenate([load(v+str(m)+'_'+k)for k in '08'],axis=1)for m in (11,12)])for v in 'uv'],-1)
 mask=data==-32768;assert (mask==mask[0]).all() and np.array_equal(mask[...,0],mask[...,1])
 # Independent full-domain files, December surface and November surface.
 sys.path.insert(0,'../../flaparrival/src')
 from pack import parse
 for j,v in enumerate('uv'):
  full=[]
  for m in [11,12]:
   n=v+'2014'+str(m);full.append(parse(n,Path('../../flapnative/validated',n).read_bytes())[1][:,210:331,160:281])
  assert np.array_equal(np.concatenate(full),data[:,0,:,:,j])
 data=data.astype(float)*.0003051851;data[mask]=np.nan
 return data
def interp(raw,t,x,y,z,dx,dt):
 days=np.r_[np.arange(0,30,dt),np.arange(30,61,dt)]+.5
 f=raw[(days-.5).astype(int),:,::dx,::dx]
 q=(x-46)/(dx*.1);p=(y+27)/(dx*.1)
 assert min(q.min(),p.min())>=0 and max(q.max(),p.max())<120/dx
 k=np.searchsorted(days,t,side='right')-1;assert k.min()>=0 and k.max()+1<len(days)
 a=(t-days[k])/(days[k+1]-days[k])
 layers=[0]if z==2.5 else [1,2]
 frac=0 if z==2.5 else (z-48.45497512817383)/(56.7180061340332-48.45497512817383)
 vals=[]
 for level in layers:
  wet=np.isfinite(f[0,level,:,:,0])
  def sample(j):
   out=np.zeros((len(x),2));weight=np.zeros(len(x))
   for dr in [0,1]:
    for dc in [0,1]:
     xx=q.astype(int)+dc;yy=p.astype(int)+dr
     w=(1-np.abs(p-yy))*(1-np.abs(q-xx))*wet[yy,xx]
     out+=np.nan_to_num(f[j,level,yy,xx])*w[:,None];weight+=w
   return out/np.maximum(weight[:,None],1e-99)
  v=(1-a[:,None])*sample(k)+a[:,None]*sample(k+1)
  v[~wet[np.floor(p+.5).astype(int),np.floor(q+.5).astype(int)]]=np.nan;vals.append(v)
 return vals[0]*(1-frac)+vals[-1]*frac
def controls():
 r=np.random.default_rng(15120);n=4096
 t=r.uniform(1,60,n);x=r.uniform(46.1,57.9,n);y=r.uniform(-26.9,-15.1,n)
 tt,zz,yy,xx=np.ogrid[.5:61:1,:3,:121,:121];zz=np.array([2.5,48.45497512817383,56.7180061340332])[None,:,None,None]
 def sol(t,z,x,y):return np.stack([t*.002+z*.003+x*.013-y*.0017,t*.005-z*.0019-x*.003+y*.004],axis=-1)
 demo=sol(tt,zz,46+xx*.1,-27+yy*.1)
 for dx,d in [(1,1),(4,1),(4,3)]:
  for z in [2.5,52.34]:
   got=interp(demo,t,x,y,z,dx,d)
   assert abs(got-sol(t,z,x,y)).max()<1e-12 and np.min(norm(got-got[:,::-1]))>.3
 demo[:,:,60,60]=np.nan
 assert np.isnan(interp(demo,t,x*0+52,y*0-21,52.34,1,1)).all()
 print('24576 injected currents and 4096 dry-node cases pass')
def norm(x):return np.linalg.norm(x,axis=-1)
def analyze():
 controls();data=field()
 raw=list(csv.DictReader(open('../../flapgauge/src/fncm_firstbin.csv')))
 assert len(raw)==1418 and sum(r['local']=='1'for r in raw)==224
 a=[r for r in raw if r['good']=='1'and abs(float(r['depth_m'])-52.34)<.01]
 assert all(r['ew_qc']==r['ns_qc']==r['depth_qc']=='1'for r in a)
 def col(k):return np.array([float(r[k])for r in a])
 t=np.array([(dt.datetime.fromisoformat(r['time'])-dt.datetime(2014,11,1,tzinfo=dt.timezone.utc)).total_seconds()/86400 for r in a])
 x,y=col('longitude'),col('latitude');obs=np.column_stack([col('ew_ms'),col('ns_ms')])
 assert np.all(np.diff(t)>0) and norm(obs).max()<4
 local=col('local')==1;assert sum(local)==173
 az,_,distance=Geod(ellps='WGS84').inv(x[0],y[0],x[-1],y[-1])
 axis=np.array([np.sin(np.radians(az)),np.cos(np.radians(az))]);orth=axis[::-1]*[1,-1]
 sets={'near':local,'outside':~local,'inner':col('km_center')<=100}
 scores=[];profiles=[];null=[]
 for dx,d in [(1,1),(4,1),(4,3)]:
  for z in [52.34,2.5]:
   values=np.stack([interp(data,t+i,x,y,z,dx,d)for i in range(-24,25)])
   m=values[24];valid=np.isfinite(m[:,0]);assert np.array_equal(np.isfinite(values[:,:,0]),np.broadcast_to(valid,(49,len(m))))
   if dx==1:
    direct=RGI((np.arange(61)+.5,[2.5,48.45497512817383,56.7180061340332],np.arange(121)*.1-27,np.arange(121)*.1+46),data)
    comp=direct(np.column_stack([t,np.full(len(t),z),y,x]));common=valid&np.isfinite(comp[:,0])
    assert np.sum(common)>.8*len(a)and abs(comp[common]-m[common]).max()<1e-9
   if z==52.34 and dx==1:
    profiles=[[int(id),int(b),float(h),*o,*v]for id,b,h,o,v in zip(col('idx'),local,t,obs,m)]
   for tag,region in sets.items():
    keep=region&valid;u=obs[keep];v=m[keep];err=v-u
    avg=norm(err).mean();errors=np.mean(norm(values[:,keep]-u[None]),axis=1)
    null.extend([[tag,dx,d,z,j-24,e]for j,e in enumerate(errors)])
    scores.append([tag,dx,d,z,region.sum(),keep.sum(),*u.mean(0),*v.mean(0),norm(u).mean(),avg,norm(u-v.mean(0)).mean(),norm(u-u.mean(0)).mean(),norm(v[:,::-1]-u).mean(),norm(v+u).mean(),np.mean(np.abs(err@axis)),np.mean(np.abs(err@orth)),np.mean((v*u).sum(1)>0),np.median(np.delete(errors,24)),sum(np.delete(errors,24)<=avg)])
 save('profiles','index local day observed_e observed_n predicted_e predicted_n',profiles)
 save('scores','region dx dt depth candidates n ue un ve vn zero error fieldmean fittedmean swap reverse along across same shiftmedian shifts_as_good',scores)
 save('shifts','region dx dt depth shift_days error',null)
 print('used QC1 depth-matched',len(a),'azimuth',az,'distance',distance)
if __name__=='__main__':analyze()
