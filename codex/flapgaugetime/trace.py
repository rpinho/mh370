from raw import *
tickday=np.array([idx(m,1)for m in range(1,11)])
ticks=np.array([115,185,250,321,389,460,529,600,671,740])
coef=np.polyfit(tickday,ticks,1)
def where(t,cal='fit'):
 if cal=='fit':return np.polyval(coef,t)
 if cal=='piece':return np.interp(t,tickday,ticks)
 if cal=='ends':return np.interp(t,tickday[[0,-1]],ticks[[0,-1]])
 raise ValueError
def audit(a):
 np.testing.assert_array_equal(np.where((a[47,110:802]<150).all(-1))[0]+110,np.r_[ticks,801])
 np.testing.assert_array_equal(np.where((a[:,119]<150).all(-1))[0],[42,135,228,321,414,506])
 assert np.max(abs(where(tickday)-ticks))<.6
def columns(a,strict=False):
 w=a.shape[1]
 red=a[:,:,0];other=a[:,:,1:].max(axis=-1);mask=(red>=200)&((red-other)>=130)
 if strict:mask=(red==255)&(other==0)
 # Plot between x-axis and y coordinate 300 (0.444 m/s), away from legend; assert no residual curve above this band
 assert not mask[120:300,:].any()
 c=np.full((w,7),np.nan)
 for x in range(115,802):
  ys=np.flatnonzero(mask[300:506,x])+300
  if not len(ys):continue
  weights=(red-other)[ys,x]
  v=(506-ys)/464
  c[x]=[np.median(v),v.min(),v.max(),np.average(v,weights=weights),np.mean([v.min(),v.max()]),len(ys),ys[-1]+1-ys[0]]
 return c
def sample(c,t,cal='fit',avg=False,allow_missing=False):
 x=where(t,cal)
 if not allow_missing:assert np.all(np.isfinite(c[np.floor(x).astype(int),0])) and np.all(np.isfinite(c[np.ceil(x).astype(int),0]))
 v=np.column_stack([np.interp(x,np.arange(len(c)),col)for col in c.T])
 if avg:
  shifted=np.column_stack([where(t+dt,cal)for dt in np.linspace(-.48,.48,25)])
  v[:,0]=np.mean(np.interp(shifted,np.arange(len(c)),c[:,0]),axis=1)
 return v
def rose(a,origin=(227,208),s=65):
 r=np.arange(0,145);angles=np.arange(16)*22.5
 vv=[]
 for angle in angles:
  t=np.radians(angle+np.arange(-5,5.01,1))[:,None]
  x,y=np.rint(origin[0]+r*np.sin(t)).astype(int),np.rint(origin[1]-r*np.cos(t)).astype(int)
  c=np.ptp(a[y,x],axis=-1)
  z=((c>s)*r).max(1)
  vv.append(np.median(z))
 return np.array(vv)*.4/153.5
if __name__=='__main__':
 a=image(266);audit(a);c=columns(a);q=columns(a,True)
 print(coef,'gutter',np.nanmedian(c[410:570,6]))
 for lo,hi in windows:
  for k in [c,q]:
   x1,x2=map(int,where(np.array([lo+1,hi])+0.5))
   print('edges',x1,x2,'missing',np.flatnonzero(~np.isfinite(k[x1:x2,0]))+x1)
   t=np.arange(lo+2,hi-1)+.5
   d=sample(k,t,allow_missing=True)
   print('timing',len(t),'mean',np.round(d.mean(0),4),'median',np.round(np.median(d,0),4))
 for s in [40,65,95]:
  f=rose(image(268),s=s)
  print(s,np.round(f,3),f.sum(),f[9:].sum(),f[1:8].sum())
