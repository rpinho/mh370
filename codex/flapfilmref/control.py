from check import *
def controls():
 z=np.array([1.,0.]);a=np.array([0.,1.])
 assert np.allclose(rotate(z,90),a) and bearing(z)==90 and bearing(a)==0 and diff(a,z)==90 and diff(z,a)==-90
 assert np.allclose(rotate(-z,90),-a)
 rng=np.random.default_rng(7032)
 N=5000
 ang=rng.uniform(-180,180,N)
 W=np.c_[np.sin(np.deg2rad(ang)),np.cos(np.deg2rad(ang))]*rng.uniform(.08,.2,(N,1))
 L=rotate(unit(W),20)*((mag(W)+.1)[:,None])
 D=rng.uniform(-.2,.2,(N,1,2))
 V=np.zeros((N,10,2))+D;V[:,0]+=L;V[:,2:5]+=W[:,None,:]
 t=np.arange(8)
 orig=rng.uniform(0,200,size=(N,1,10,2))
 T=orig+V[:,None]*t[None,:,None,None]*150/scale
 q=vel(speed(T,'ols'));assert np.allclose(q['W'],W)and np.allclose(q['L'],L)
 C=vel(speed(T[:,:,:]*0+orig,'ols'));assert max(mag(C['L']))<1e-12
 assert np.allclose(diff(L,W),20)
 P=vel(speed(T+rng.uniform(-2,2,T.shape),'ols'))
 assert np.quantile(abs(diff(P['L'],P['W'])-20),.95)<4
 assert np.quantile(abs(mag(P['L'])-mag(P['W'])-.1),.95)<.01
 shuffled=X[np.argsort(rng.random((N,15)),axis=1)+2]
 v=vel(speed(shuffled,'ols'))
 actual=vel(speed(X[2:17],'ols'))
 null=mag(v['E'])
 assert abs(v['E'].mean(axis=0)).max()<.003
 assert np.quantile(null,.995)<mag(actual['E'])
 print('injection',N,'95th abs error degrees',np.quantile(abs(diff(P['L'],P['W'])-20),.95),'m/s',np.quantile(abs(mag(P['L'])-mag(P['W'])-.1),.95))
 print('scramble mean E',v['E'].mean(axis=0),'99.5th norm',np.quantile(null,.995),'actual',mag(actual['E']))
 # Independent scale x longitude and y latitude checked via geodesic endpoint inversion
 lonlat=np.zeros_like(X)
 lonlat[...,0]=147.278+(X[...,0]-137)*.018/719
 lonlat[...,1]=-43.060-(X[...,1]-77)*.009/492
 for i,j in [(2,9),(9,16)]:
  az,_,length=G.inv(lonlat[i,:,0],lonlat[i,:,1],lonlat[j,:,0],lonlat[j,:,1])
  alt=np.stack([np.sin(np.radians(az)),np.cos(np.radians(az))],axis=-1)*length[:,None]/((j-i)*150)
  assert max(mag(alt-speed(X[i:j+1])))<.0001
 # Derive reference points from published figure in report.
 d=mu.open('raw/drift2.pdf');p=d[16].get_pixmap(matrix=mu.Matrix(2.5,2.5))
 r,g,b=np.frombuffer(p.samples,dtype=np.uint8).reshape(p.height,p.width,3).astype(float).transpose(2,0,1)
 mask=(r>160)&(g<140)&(b>160);red=(r>160)&(g<120)&(b<120)
 def center(m,x,y,dx=6,dy=8):
  v,u=np.where(m[y-dy:y+dy+1,x-dx:x+dx+1])
  assert len(u)>=10
  return (x-dx+u.mean(),y-dy+v.mean())
 R=[]
 for k,(x,y,z,h,j)in enumerate([(604,408,536,903,1215),(697,380,525,947,1263)]):
  u,v=center(mask,x,y)
  _,s=center(red,x,z)
  _,m=center(mask,x,h)
  _,w=center(mask,x,j)
  R.append(dict(label='12.2.'+str(k+1),wind=(u-225.5)*14/731.5,FLspeed=(696.5-v)*.25/338,wavespeed=(696.5-s)*.25/338,FLleft_wind=(917-m)*20/42,FLleft=(1328-w)*20/84))
 save('fig231',R)
 print(R)
if __name__=='__main__':controls()
