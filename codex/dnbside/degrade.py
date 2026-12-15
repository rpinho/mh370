from test import *
def sel(name,d):
 return np.where((labels[kid.astype(int)]==name)&(day==d))[0].item()
def scale(a):
 ring=a[...,radius>2]
 b=np.nanmedian(ring,axis=-1)
 s=1.4826*np.nanmedian(abs(ring-b[...,None]),axis=-1)
 return (a-b[...,None,None])/np.maximum(s[...,None,None],1e-12),b,s
def signal(a):
 q=scale(a)[0]
 H=(q[...,5,4]+q[...,5,6])/2
 V=(q[...,4,5]+q[...,6,5])/2
 neigh=q[...,radius==1].max(axis=-1)
 return q[...,5,5],H,V,neigh
def flare():
 rows=[]
 for idx in range(len(day)):
  if moon[idx]<=10000 or scan[idx]:continue
  name=labels[int(kid[idx])]
  if name!='s_4548'and name!='candidate'and name!='Perak':continue
  patch=A[idx,40:51,40:51]
  z,b,s=scale(patch);p,H,V,n=signal(patch)
  rows.append(dict(name=name,day=int(day[idx]),meters=delta[idx],count=np.isfinite(patch).sum(),inside=int(2<=u[idx]%16<=13),
    b=b,s=s,z=float(p),horizontal=H,vertical=V,neighbor=n,raw=patch[5,5],top=bool(p==np.nanmax(z[3:8,3:8])),ratio=n/p if p>=8 else '',flankFraction=H/p if p>=8 else ''))
 save('fixed',rows)
def degrade():
 target=A[sel('candidate',66),40:51,40:51]
 tc,th,tv,tn=signal(target)
 assert np.allclose([tc,th,tn],[12.55897,-1.61243,4.89361],atol=1e-5)
 names=labels[kid.astype(int)]
 nullpool=[]
 for idx in np.where((moon>10000)&(np.isin(names,['Rondo','Benggala','Breueh','Perak','candidate']))&(scan==0))[0]:
  m,n=np.mgrid[6:85,6:85]
  ok=(np.hypot(m-45,n-45)>=12)&((u[idx]+m-45)%16==9)
  i,j=m[ok],n[ok]
  yes=A[idx,i[:,None,None]+R,j[:,None,None]+C]
  ok=np.isfinite(yes).all(axis=(1,2))
  nullpool.append(yes[ok])
 clean=np.concatenate(nullpool)
 bg,b,s=scale(clean)
 use=(abs(b-.266)<.1)&(s>.03)&(s<.10)
 bg=bg[use][:,radius<=2].reshape(-1,5,5)
 print('Null cutouts',len(clean),'matched',len(bg))
 # Transparent stress on shape, no optical calibration. Keep entire measured 5x5.
 rows=[]
 panel=list(csv.DictReader(open('radius.csv')))
 emitted=set()
 for item in panel:
  if item['main']!='1' or item['name']=='candidate':continue
  key=(item['day'],item['I'],item['J'])
  if key in emitted:continue
  emitted.add(key)
  h=sel(item['name'],int(item['day']))
  i,j=int(item['I'])-int(u[h])+45,int(item['J'])-int(v[h])+45
  Y=A[h,i-5:i+6,j-5:j+6]
  img,baseline,s=scale(Y);img=img[3:8,3:8]/img[5,5]
  assert np.isfinite(img).all()
  sim=bg+tc*img[None,:,:]
  peak=sim[:,2,2]
  flank=(sim[:,2,1]+sim[:,2,3])/2
  neighbor=sim[:,radius[3:8,3:8]==1].max(axis=1)
  valid=(sim.max(axis=(1,2))==peak)&(peak>=8)&(peak<20)
  low=flank<=th;enough=neighbor>=tn
  rows.append(dict(name=item['name'],day=item['day'],row=int(item['I'])%16,centerScale=float(item['z']),b=baseline,mad=s,originalRatio=float(item['zn'])/float(item['z']),
       flankFraction=np.mean(img[2,[1,3]]),n=len(sim),passN=sum(valid),low=sum(low&valid),high=sum(enough&valid),both=sum(low&enough&valid)))
 save('degraded',rows)
 # direction support null and deliberate injected bright symmetric and dim symmetric trials
 checks=[]
 for pair,label in [((0,0),'impulse'),((0,tn),'two_adjacent'),((.29934,tn),'gaussian_approx'),((th,tn),'candidate'),((1.61243,tn),'positive_wings')]:
  x=bg.copy()
  x[:,2,2]+=tc
  x[:,3,2]+=pair[1]
  x[:,2,1]+=pair[0];x[:,2,3]+=pair[0]
  accept=(x.max(axis=(1,2))==x[:,2,2])&(x[:,2,2]>=8)&(x[:,2,2]<20)
  low=(x[:,2,1]+x[:,2,3])*.5<=th
  high=x[:,radius[3:8,3:8]==1].max(axis=1)>=tn
  checks.append(dict(name=label,n=len(accept),passN=sum(accept),low=sum(low&accept),high=sum(high&accept),joint=sum(low&high&accept)))
 save('injections',checks)
if __name__=='__main__':flare();degrade()
