import struct,zlib,collections,hashlib
from selection import *
from controls import stitch,controls
from pyproj import Transformer
from pathlib import Path
controls()
r=list(csv.DictReader(open('mapped.csv')))
pins=[p for p in csv.DictReader(open('catalog.csv')) if p['source']=='catalog'];assert len(pins)==43
pinxy=np.array([[float(p['lon']),float(p['lat'])]for p in pins])
t=np.load('tiles.npz');ref=t['ref']
blank,alt,ids,ll=choose(r,ref)
g=Geod(ellps='WGS84')
D=np.load('depth.npz')
X,Y,Z=[D[q]for q in 'XYZ']
xf,yf=Transformer.from_crs(4326,3857,always_xy=True).transform(*ll.T)
assert np.max(abs(X-xf))<=75 and np.max(abs(Y-yf))<=75
assert np.max(abs(X-(ll[:,0]*np.pi/180)*6378137))<=75
assert np.max(abs(Y-np.arcsinh(np.tan(np.deg2rad(ll[:,1])))*6378137))<=75
im={}
for k in (0,1):
 im[k]={}
 for seq in t.files:
  if seq.startswith(f't{k}_'):
   u=t[seq].tobytes()
   assert struct.unpack('<I',u[:4])[0]==len(u)-8 and u[-4:]==u[-8:-4]
   im[k][int(seq.split('_')[1])]=np.frombuffer(zlib.decompress(u[4:-4]),'u1').reshape(512,512)
 print('tiles',k,len(im[k]))
def value(k,x,y):
 n=int((ref[k,4]+511)//512)
 return int(im[k][y//512*n+x//512][y%512,x%512])
def xy(k,j):
 L,T,dx,dy,w,h=ref[k]
 return np.floor((ll[j]-[L,T])/[dx,-dy]).astype(int)
au=next(j for j,v in enumerate(r) if v['auv']=='1')
print('positive AUV control',au,value(0,*xy(0,au)))
assert value(0,*xy(0,au))>0
for k in (2,3):
 L,T,dx,dy,w,h=ref[k]
 assert all(not(L-.02<=ll[j,0]<L+w*dx+.02 and T-h*dy-.02<ll[j,1]<=T+.02) for j in blank)
def stats(k,j,out):
 L,T,dx,dy,w,h=ref[k]
 x,y=xy(k,j);lon,lat=ll[j]
 n=int((w+511)//512)
 name=['auv','dt'][k]
 out[name]=value(k,x,y)
 if j not in blank:return
 pad=270
 q=stitch(x,y,n,im[k],pad=pad)
 shift=np.arange(-pad,pad+1)
 u=L+(x+shift+.5)*dx;v=T-(y+shift+.5)*dy
 assert min(lon-u[0],u[-1]-lon)*85000>1010 and min(v[0]-lat,lat-v[-1])*110000>1010
 assert abs(lon-u[pad])<=dx/2 and abs(lat-v[pad])<=dy/2
 # Cross-check selected pixels at offsets and all tile boundaries independently
 ix=np.unique(np.r_[0,pad,2*pad,np.where(((x+shift)%512)<=1)[0],np.where(((x+shift)%512)==511)[0]])
 iy=np.unique(np.r_[0,pad,2*pad,np.where(((y+shift)%512)<=1)[0],np.where(((y+shift)%512)==511)[0]])
 for i in ix:
  for b in iy:assert q[b,i]==value(k,x+i-pad,y+b-pad)
 # Accurate WGS84 radii for all visible samples, including nearest and threshold tests
 i,b=np.where(q>0)
 if len(i):
  d=g.inv(np.full(len(i),lon),np.full(len(i),lat),u[b],v[i])[2]
  approx=np.hypot((u[b]-lon)*111320*np.cos(np.deg2rad(lat)),(v[i]-lat)*111132)
  assert np.max(abs(d/approx-1))<.005
  pos=d.argmin()
  out[name+'_nearest_m']=round(float(d[pos]),3) if d[pos]<=1000 else ''
  out[name+'_near_lon']=round(float(u[b[pos]]),8) if d[pos]<=1000 else ''
  out[name+'_near_lat']=round(float(v[i[pos]]),8) if d[pos]<=1000 else ''
 else:
  d=np.array([])
  out[name+'_nearest_m']=out[name+'_near_lon']=out[name+'_near_lat']=''
 for radius in (100,250,500,1000):out[name+str(radius)]=int(sum(d<=radius))
for j in ids[50:]:
 q={};stats(0,j,q);stats(1,j,q)
 assert int(r[j]['dt'])==1 and (q['dt']==0)==(j==327)
 print('paired control',j,q)
 if j==327:
  a,b=xy(1,j)
  box=stitch(a,b,int((ref[1,4]+511)//512),im[1],pad=15)
  L,T,dx,dy=ref[1,:4]
  i,u=np.where(box>0)
  d=g.inv(np.full(len(i),ll[j,0]),np.full(len(i),ll[j,1]),L+(a+u-15+.5)*dx,T-(b+i-15+.5)*dy)[2]
  print('overview false positive',j,'nearest native pixel m',d.min().round(3),len(i))

out=[]
for j,a in zip(blank,alt):
 q=r[j]
 row=dict(row=j,control=a,duration=q['duration'],mode=q['mode'],lon=q['lon'],lat=q['lat'],outside=int(all(q[f]=='0' for f in ('atsb','oi18','oi25'))),display_1km=q['display_1km'])
 stats(0,j,row);stats(1,j,row)
 row['blank_center']=int(max(row['auv'],row['dt'])==0)
 row['blank_1km']=int(row['auv1000']+row['dt1000']==0)
 dep=Z[j]
 row['elevation_m']=round(dep[3,3],1)
 row['finite3']=np.isfinite(dep[2:5,2:5]).sum()
 row['finite7']=np.isfinite(dep).sum()
 row['relief7_m']=round(np.nanmax(dep)-np.nanmin(dep),1) if np.isfinite(dep).any() else ''
 d=g.inv(*np.broadcast_to(ll[j],pinxy.shape).T,*pinxy.T)[2]
 row['nearest_catalogue']=pins[d.argmin()]['id']
 row['catalog_km']=round(float(d.min()/1000),3)
 out.append(row)
with open('results.csv','w') as f:
 w=csv.DictWriter(f,list(out[0]));w.writeheader();w.writerows(out)
for group in (out,[v for v in out if v['outside']],[v for v in out if not v['outside']]):
 print('sample',len(group),'blank centers',sum(q['blank_center']for q in group),'blank 1km',sum(q['blank_1km']for q in group))
 print('rows with visible pixels within 100,250,500,1000')
 for k in ('auv','dt'):print(k,*[sum(q[k+str(m)]>0 for q in group)for m in [100,250,500,1000]])
 print('finite depth',sum(np.isfinite(q['elevation_m'])for q in group),'full7',sum(q['finite7']==49 for q in group),'range',np.nanmin([q['elevation_m']for q in group]),np.nanmax([q['elevation_m']for q in group]))
 print('nearest pin',min(q['catalog_km']for q in group))
print('group',collections.Counter((q['outside'],q['blank_1km'],q['mode'],q['duration'])for q in out))
print('nearest',sorted([(q['dt_nearest_m'],q['row'])for q in out if q['dt_nearest_m']!='']))
joint=[q for q in out if q['outside'] and q['blank_1km'] and all(r[q['row']][name+'_1km']=='0'for name in ('atsb','oi18','oi25','dt_vector'))]
print('joint sample',len(joint),'missing depth',[(q['row'],q['finite7'])for q in joint if not np.isfinite(q['elevation_m'])])
assert len(joint)==29 and sum(q['blank_center'] for q in out)==50
