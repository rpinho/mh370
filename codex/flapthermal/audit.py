from match import *
import h5py
d=read();same=read(False);rows=[]
for tag in 'AG':
 for rad in (75,100,150,200):
  for mode in (['q5','clear','smooth'] if rad==150 else ['q5']):
   dist=[]
   for a,v in d.items():
    if a[0]!=tag:continue
    z=use(v,mode);m=np.isfinite(z)&(D<=rad)
    if m.sum()<.7*(D<=rad).sum():continue
    z=z[m]
    p0,res=plane(z,X[m],Y[m])
    dist.append([a[1],a[2],*p0,np.std(res),np.median(v[4][m]),np.median(v[3][m])])
    rows.append(dict(tag=tag,day=a[1],slot=a[2],radius=rad,mode=mode,n=m.sum(),center=p0[0],x=p0[1],y=p0[2],roughness=np.std(res),error=np.median(v[4][m]),cloud=np.median(v[3][m])))
   if len(dist):
    z=np.array(dist)
    print(tag,rad,mode,len(z),'east-/north+ counts',sum(z[:,3]<0),sum(z[:,4]>0),'median center gradient x y RMS err cloud',np.round(np.nanmedian(z[:,2:],axis=0),3))
    if rad==150 and mode=='q5':
     print('first 7d and last 7d centers',[(len(arr),round(float(np.median(arr)),3)) for arr in (z[z[:,0]<14,2],z[z[:,0]>=18,2])])
save('slope',rows)
assert abs(np.nanmedian(d['G',14,0][2]-same['G',14,0][2])-3.4)<1e-6
assert abs(np.nanmedian(d['A',8,0][2]-same['A',8,0][2])-339/3600)<1e-6
count=0
for file,url in paths():
 day=int(file.name[1:3]);tag=file.name[0]
 if day not in range(7,25):continue
 with h5py.File(file) as f:
  q=f['quality_level'][:,202:234,1072:1106]
  z=f['sea_surface_temperature'][:,202:234,1072:1106]
  for k in [0,1]:
   v=d[tag,day,k]
   assert np.allclose(z[k][q[k]==5]/100,v[0][q[k]==5],atol=5e-5,rtol=0)
   count+=np.sum(q[k]==5)
print('independent quality-5 raw cells',count)
z={k:use(v,'q5') for k,v in d.items()}
for tag in 'AG':
 for rad in [75,100,150,200]:
  n=fwd=rev=rec=clock=0
  for a in z:
   if a[0]!=tag:continue
   b=(tag,a[1]+3,a[2])
   if b not in z:continue
   n+=1
   def cmp(a,b,src):return check(z[a],z[b],rad,src[a][2],src[b][2])
   f=cmp(a,b,d);r=cmp(b,a,d)
   clock+=cmp(a,b,same)['reason']!=f['reason']
   fwd+=f['reason']=='pass';rev+=r['reason']=='pass'
   rec+=int(f['reason']==r['reason']=='pass' and np.hypot(f['ix']+r['ix'],f['iy']+r['iy'])<=1)
  print(tag,rad,'pairs, forward, reverse, both reciprocal, clock changes',n,fwd,rev,rec,clock)
print('same-date independent gradient estimates with >=70% joint in 150 km')
for slot in (0,1):
 out=[]
 for day in range(7,25):
  a='A',day,slot;b='G',day,slot
  if b not in d:continue
  m=(D<=150)&np.isfinite(z[a]+z[b])
  if m.sum()<.7*(D<=150).sum():continue
  e,f=[plane(z[k][m],X[m],Y[m]) for k in [a,b]]
  ang=np.rad2deg(np.arccos(np.clip(e[0][1:]@f[0][1:]/np.linalg.norm(e[0][1:])/np.linalg.norm(f[0][1:]),-1,1)))
  out.append([day,abs(np.median((d[a][2]-d[b][2])[m])),ang,np.corrcoef(e[1],f[1])[0,1]])
 print(slot,np.round(out,3))
