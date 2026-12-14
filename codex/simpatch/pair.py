from test import *
def lab():
 rng=np.random.default_rng(43);n=8192
 for ep in ['spline','linear']:
  s,v=sat(ep)
  y=rng.uniform(-39,-25,n);h=rng.uniform(1,12000,n);x=m.lon(y,h,rng.uniform(18300,18500,n))
  az=rng.uniform(-180,180,n);speed=rng.uniform(10,230,n);vz=rng.uniform(-190,60,n)
  f=m.frequency(m.t0,x,y,h,speed/m.K,az,-38,down=-vz)
  V=np.column_stack([speed*np.sin(az*m.D),speed*np.cos(az*m.D),vz])
  l,u=levels(np.stack([V,V],1),1,'spline',0,0)
  assert np.all((l<=f)&(f<=u))
  assert np.sum((f<l[::-1])|(f>u[::-1]))>6000
 print('16384 random request frequencies and shuffles with nominal spline')
def levels(V,w,ep,j,extra):
 s,v=sat(ep);c=constants(ep,500)
 dist=C*.5e-6*(495679+18400)-norm(s[0]-peri)
 pad=C*.5e-6*500+4000+norm(s[1]-s[0])
 lo=(s[j,2]+6330000*np.sin(np.deg2rad(24.9)))/(dist+pad)
 hi=(s[j,2]+6400000*np.sin(np.deg2rad(40)))/(dist-pad)
 ref=112-L*(s[j]-peri)@v[j]/norm(s[j]-peri)
 base=ref+K*abs(v[j,2])*np.array([lo,hi])
 delta=K*norm(v[j,:2])+extra+c['hor']*norm(V[...,:2])+(c['hor']*4*np.sqrt(2)+(c['hi']+c['dz'])*.3048)/w
 a,b=V[...,2]*(c['lo']-c['dz']),V[...,2]*(c['hi']+c['dz'])
 return (base[0]+np.minimum(a,b)-delta).min(1),(base[1]+np.maximum(a,b)+delta).max(1)
def run():
 lab()
 rows=[]
 for ep in ['spline','linear']:
  for bias in [0,10]:
   for case,p in dataset():
    for w in [1,2,4]:
     f=data(case,p,w,ep,bias)
     if not f:continue
     a,b,v,u=cells(p,'w'+str(w),lag)
     ix=np.searchsorted(a,[r[3]for r in f])
     l0,h0=levels(v[ix],w,ep,0,bias)
     l1,h1=levels(u[ix],w,ep,1,bias)
     lo=np.maximum(np.maximum(182-h0-18-6,-2-h1-18),0)
     hi=np.minimum(np.minimum(182-l0+28,-2-l1+28),130)
     for k in np.flatnonzero(lo<=hi):
      row=f[k]
      dd=np.array(row[5::2])*1.01+812
      hh=np.maximum(0,np.array(row[6::2])-1)
      geo=frame(*centre,ep)
      def sc(t):return scale(upper(dd+t,hh,geo))
      left,right=0,50000
      assert sc(right)<1
      for _ in range(19):
       mid=(left+right)*.5
       if sc(mid)>1:left=mid
       else:right=mid
      rows.append(dict(case=case,ep=ep,w=w,bias=bias,a=row[3],b=row[4],scale0=round(float(sc(0)),5),tail=int(left)))
   for j in [3,4,5,6,10]:
    ok=[r for r in rows if r['case']==j and r['ep']==ep and r['bias']==bias]
    print(ep,bias,j,len(ok),min([r['tail']for r in ok],default=None))
 save('joint',rows)
if __name__=='__main__':run()
