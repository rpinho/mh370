from bounds import *
# At each time interval, g is bounded above by the chord of its endpoint bounds.
# Every chart segment whose time interval can overlap that interval extended by lag is eligible.
def closest(A,B):
 d=B-A
 t=np.clip(-np.sum(A*d,-1)/np.maximum(1e-30,np.sum(d*d,-1)),0,1)
 return norm(A+t[...,None]*d)
def test():
 r=np.random.default_rng(415);theta=r.uniform(0,6.28,4096);n=np.c_[np.cos(theta),np.sin(theta)];p=n[:,::-1]*[1,-1]
 rad=r.uniform(.1,39.99,4096)
 a=n*rad[:,None]-p*r.uniform(.1,4,(4096,1));b=a+p*r.uniform(4,9,(4096,1))
 assert np.max(abs(closest(a,b)-rad))<1e-8 and (closest(a+100*n,b+100*n)>40).all()
 assert np.max(abs(closest(a,a)-norm(a)))<1e-8
 print('4096 circle placements and misses, erroneous radii recovered after scramble',sum(abs(closest(a,np.roll(b,1,0))-rad)<1e-8))
def gates(a,hi,d,band):
 # Each velocity interval can borrow an entire 1 s chart segment when their time ranges, expanded by the stated band, touch.
 j=np.arange(len(d))
 l=np.maximum(0,np.searchsorted(a,j-band,side='left')-1)
 r=np.minimum(len(a)-1,np.searchsorted(a,j+1+band,side='right'))
 out=np.full(len(j),-np.inf)
 valid=(j+1+band>=a[0])&(j-band<=a[-1])
 for s in range(int((r-l).max()+1)):
  ix=valid&(l+s<=r);out[ix]=np.maximum(out[ix],hi[l[ix]+s])
 for m in np.arange(0,len(d),133):
  ids=(a[1:]>=m-band)&(a[:-1]<=m+1+band)
  assert out[m]==np.maximum(hi[1:],hi[:-1])[ids].max(initial=-np.inf)
 return out
def run():
 test()
 centers={'nom':[532.856,503.718],'tight':[532.16,502.91],'aff':[528.72,496.11],'free4':[534.79,490.77]}
 out=[]
 for k,p in dataset():
  curves={}
  for key,c in centers.items():
   b=np.loadtxt(key+'.csv',delimiter=',')[k-1];x,y=((p[:,:2]-p[-1,:2])/[1852,-1852]).T
   q=np.column_stack([b[0]+b[2]*x-b[3]*y,b[1]+b[3]*x+b[2]*y])
   if len(b)>4:q[:,1]+=b[4]*x+b[5]*y
   curves[key]=closest(q[:-1]-c,q[1:]-c)
  for w in [1,2,4]:
   a,v,u=slopes(p,w,lag)
   for ep in ['spline','linear']:
    coef=constants(ep,500)
    z=envelope(v-u,u,coef)[1]
    error=(2*coef['hi']+coef['dz'])*.3048/w+(2*coef['hor']+coef['dh'])*4*np.sqrt(2)/w
    for band in [0,lag]:
     m=gates(a,z+error,curves['nom'],band)
     for key,d in curves.items():
      row=dict(k=k,width=w,eph=ep,band=band,fit=key)
      for h in [132,152,184]:row['px'+str(h)]=round(d[m>=h].min(initial=9999.),4)
      for r in (10,40,60,80):row['hz'+str(r)]=round(m[d<=r].max(initial=-9999.),4)
      out.append(row)
 save('joint',out)
 for keys in [['nom'],list(centers)]:
  for band in [0,lag]:
   group=[r for r in out if r['fit']in keys and r['band']==band]
   print(keys,band,len(group))
   for a in ('px132','px152','px184','hz10','hz40','hz60','hz80'):
    f=(min if a.startswith('px')else max)(group,key=lambda r:r[a])
    print(a,f[a],f['k'],f['width'],f['fit'],f['eph'])
if __name__=='__main__':run()
