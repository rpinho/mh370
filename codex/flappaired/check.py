from setup import *
rng=np.random.default_rng(2370)
for j,key in enumerate(['u_clim','u_soda','u_wind','kh']):
 mth=[4,1,2,None][j]
 for mo in ([mth,3] if j==2 else [mth]):
  lat,lon=rng.uniform([-54,5],[12,130],(8192,2)).T
  for ii,name in enumerate([key,key.replace('u_','v_')]):
   a,b=fields[name].interp2d(lat,lon,t_idx=mo)
   p=np.zeros(2);o=[]
   for y0,x0 in zip(lat,lon):
    wet=lib.lookup(gg[j],mo or 0,y0,x0,ptr(p),ptr(p[1:]))
    o.append((wet,p[ii]))
   o=np.array(o)
   assert np.array_equal(o[:,0],b)and abs(o[:,1]-a).max()<1e-9
print('lookups agree')
def reference(soda,a,d):
 a=a.copy()
 for day,noise in enumerate(d):
  t=int((day+7)//30.4375);cl=(t+2)%12;wind=min(t,33)
  use=soda and t<22
  def vel(y,x):
   def get(k,tm):return fields[k].interp2d(y,x,t_idx=tm)[0]
   u,v=[get(l+('_soda'if use else '_clim'),t if use else cl)for l in 'uv']
   e,f=[get(l+'_wind',wind)for l in 'uv']
   return u+aw*e-bw*f,v+aw*f+bw*e
  ids=np.flatnonzero(a[:,4]==-1)
  yy,xx,aw,bw=a[ids,:4].T
  unit=m.DEG_PER_M_LAT*86400;cos=np.maximum(.15,np.cos(np.deg2rad(yy)))
  u,v=vel(yy,xx);u2,v2=vel(yy+unit*v,xx+unit*u/cos)
  sigma=np.sqrt(2*86400*fields['kh'].interp2d(yy,xx)[0])*m.DEG_PER_M_LAT
  fy=yy+unit*(v+v2)/2+sigma*noise[ids,0]
  fx=xx+unit*(u+u2)/(2*cos)+sigma*noise[ids,1]/cos
  wet=fields['u_clim'].interp2d(fy,fx,t_idx=cl)[1]
  code=np.full(len(ids),-1)
  for q,(l,h,left,right)in enumerate(boxes):
   code[(fy>=l)&(fy<=h)&(fx>=left)&(fx<=right)&(~wet|(noise[ids,2]<.15))&(code==-1)]=q
  code[((fy< -51.5)|(fy>9.5)|(fx<10.5)|(fx>124.5))&(code==-1)]=7
  advance=wet|(code!=-1)
  a[ids,0]=np.where(advance,fy,yy);a[ids,1]=np.where(advance,fx,xx)
  a[ids,4]=code;a[ids,5]=day;a[ids,6]+=~advance
  if wind==2:a[ids,7]+=1
 return a
for j in [0,1]:
 a,d=prepare(66,2,27,4096,36)
 a[:,:2]=rng.uniform([-49,11],[8,124],(4096,2))
 z=run(variants['baseline'],j,a,d)
 r=reference(j,a,d)
 assert np.array_equal(z[:,4:],r[:,4:]) and np.abs(z-r).max()<1e-6,np.abs(z-r).max()
 print('independent',j,len(a),np.abs(z-r).max(),(z[:,4]>=0).sum())
 a,d=prepare(771,0,18,8192,90)
 q=run(variants['baseline'],j,a,d)
 for tag,g in variants.items():
  assert np.array_equal(run(g,j,a,d[:54]),run(variants['baseline'],j,a,d[:54]))
  assert np.array_equal(run(g,j,a[::9],d[:,::9].copy()),run(g,j,a,d)[::9])
 zero=run(grids(changed(np.zeros_like(dry))),j,a,d)
 assert np.array_equal(q[:,:7],zero[:,:7]) and (zero[:,7]==0).all()
 assert (q[:,7]==31).all()
 flat=np.zeros((2,2,2));flat[0,0]=0
 h=grid([0,135],[-60,15],np.broadcast_to(flat,(34,2,2,2)))
 a[:,:2]=boxes[np.arange(len(a))%7].reshape(-1,2,2).mean(2)
 drytest=run((Grid*4)(h,h,h,h),j,a,d[:1],1.)
 assert (drytest[:,4]==np.arange(len(a))%7).all()
 outside=a.copy();outside[:,:2]=[-43,93]
 assert (run((Grid*4)(h,h,h,h),j,outside,d[:1],1.)[:,4]==-1).all()
 print('zero, forced and null, common prefix, thinning pass',j)
