import numpy as np,pyproj,datetime as dt
from scipy.ndimage import distance_transform_edt
from selectgdp import read,save,DAYS
import time
G=pyproj.Geod(ellps='WGS84')
epoch=dt.date(2014,3,8)
M=111195.0802335329
def grid(t,x,y,f):
 assert (np.diff(t)>0).all() and f.shape==(len(t),len(y),len(x),2)
 assert np.allclose(x,np.linspace(x[0],x[-1],len(x)),atol=.001)and np.allclose(y,np.linspace(y[0],y[-1],len(y)),atol=.001)
 return t,np.array([x[0],y[0]]),np.array([(len(x)-1)/(x[-1]-x[0]),(len(y)-1)/(y[-1]-y[0])]),f
def field(g,t,xy):
 times,start,mul,z=g
 assert times[0]<=t<=times[-1]
 k=max(1,np.searchsorted(times,t));fraction=(t-times[k-1])/(times[k]-times[k-1])
 q=(xy-start)*mul
 nx,ny=z.shape[2],z.shape[1]
 valid=np.all((q>=0)&(q<[nx-1,ny-1]),axis=1)
 q=np.where(valid[:,None],q,0)
 x,y=q.T;i=x.astype(int);j=y.astype(int);x=x-i;y=y-j
 wet=np.isfinite(z[k,j+(y>=.5),i+(x>=.5),0])
 status=np.where(valid,np.where(wet,0,2),1)
 weights=np.stack([(1-x)*(1-y),x*(1-y),(1-x)*y,x*y],axis=1)
 a=i[:,None]+[0,1,0,1];b=j[:,None]+[0,0,1,1]
 vals=(1.-fraction)*z[k-1,b,a].astype(float)+fraction*z[k,b,a].astype(float)
 bad=~np.isfinite(vals[:,:,0]);weights[bad]=0
 vals[bad]=0
 value=np.einsum('ij,ijk->ik',weights,vals)/np.maximum(1.e-12,weights.sum(1))[:,None]
 return value,status
def load():
 a=np.load('ocean.npz')
 water=np.stack([a['u'],a['v']],axis=-1).astype(np.float32)
 water[water==-32768]=np.nan;water*=.0003051851
 assert (np.isnan(water)==np.isnan(water[0,:,:,0])[...,None]).all()
 wind=np.stack([a['uwnd'],a['vwnd']],axis=-1).astype(np.float32)*.1
 w=np.load('wave.npz')['uv']
 void=~np.isfinite(w[:,:,:,0]);assert (void==(~np.isfinite(w[:,:,:,1]))).all()
 orig=w.copy()
 for j in range(len(w)):
  idx=distance_transform_edt(void[j],return_indices=True,return_distances=False)
  w[j]=w[j][tuple(idx)]
 sea=grid(a['t'],a['x'],a['y'],water);weather=grid(a['wndt'],a['wndx'],a['wndy'],wind)
 shape=(np.arange(510),np.arange(30,122.1,.5),np.arange(-48,4.1,.5))
 assert np.all(np.isfinite(w))
 return sea,weather,grid(*shape,w),grid(*shape,np.nan_to_num(orig))
def rhs(grids,t,q,model):
 v,status=field(grids[0],t,q)
 for key,scale,num in [(1,.012,1),(2,1,2),(3,-1,2),(4,1,3)]:
  k=model==key
  if k.any():
   b,r=field(grids[num],t,q[k]);v[k]+=scale*b;status[k]=np.where(status[k]>0,status[k],r)
 v[:,0]/=np.cos(np.radians(q[:,1]))
 return v/M,status
def integrate(grids,start,model,q,h=.25,days=(30,90)):
 res=np.zeros(len(q),int)
 out={}
 for step in range(round(max(days)/h)+1):
  t=start+step*h
  dt=h*86400
  v,code=rhs(grids,t,q,model)
  res=np.where(res>0,res,code)
  if step*h in days:out[int(step*h)]=(q.copy(),res.copy())
  if step*h==max(days):break
  mid=q+dt*.5*v
  v,code=rhs(grids,t+h*.5,mid,model)
  res=np.where(res>0,res,code)
  q=np.where((res==0)[:,None],q+dt*v,q)
 return out
def axes():
 sites={q['n']:(float(q['x']),float(q['y']))for q in read('outline.csv')}
 sites.update(A=(92.69278,-34.81045),SE=(92.435,-35.87))
 rows=[]
 for a,b in [('C5','C6'),('C5','C8'),('C5','C7'),('A','SE'),('C5','C4')]:
  az,_,d=G.inv(*sites[a],*sites[b]);rows.append(dict(label=a+'_'+b,az=az,km=d/1000))
 return rows
def run():
 tests=axes();save('axes.csv',tests)
 group=read('starts.csv')
 grids=load()
 rows=[]
 for day in DAYS:
  items=[q for q in group if q['day']==str(day)]
  params=[]
  for q in items:
   x=float(q['x']);y=float(q['y'])
   for model in range(5):
    params.append([q['id'],'actual',0,model,x,y])
    if q['group']=='prior'and not int(q['first']):continue
    for test in tests:
     for sign in [1,-1]:
      lon,lat,_=G.fwd(x,y,test['az'],sign*test['km']*1000)
      params.append([q['id'],test['label'],sign,model,lon,lat])
  inputs=np.array([r[4:]for r in params]);models=np.array([r[3]for r in params])
  print(day,len(items),len(inputs),flush=True)
  for h in [.25,.125]:
   use=(models<5)if h==.25 else (models<3)
   times=integrate(grids,(day-epoch).days,models[use],inputs[use],h)
   for days,(xy,status) in times.items():
    for i,k in enumerate(np.flatnonzero(use)):
     id,label,sign,m,x,y=params[k]
     rows.append(dict(id=id,day=str(day),days=days,h=h,axis=label,sign=sign,model=m,x=x,y=y,lon=xy[i,0],lat=xy[i,1],stop=status[i]))
 save('paths.csv',rows)
if __name__=='__main__':run()
