from controls import controls,stitch
import numpy as np,csv,zlib,struct,collections
from pyproj import Geod
from pathlib import Path
controls();rng=np.random.default_rng(981044)
# Coarse averaging hides some missing native cells
v=rng.integers(50,255,(4096,8,8),dtype='u1')
i,j=rng.integers(0,8,(2,len(v)))
v[np.arange(len(v)),i,j]=0
assert (v.mean((1,2))>0).all() and not v[np.arange(len(v)),i,j].any()
assert (np.roll(v,1,axis=1)[np.arange(len(v)),i,j]>0).all()
print('4096 coarse positive with one planted blank, displaced positives verified')
g=Geod(ellps='WGS84')
r=list(csv.DictReader(open('mapped.csv')))
ll=np.array([[float(a['lon']),float(a['lat'])]for a in r])
ids=[i for i,q in enumerate(r) if q['display']=='1']
assert len(ids)==370
t=np.load('windows.npz')
ref=t['ref']
assert np.array_equal(t['ids'],ids)
small=[t['small'+str(k)]for k in range(3)]
def center(k,j):
 L,T,dx,dy,w,h=ref[k]
 lon,lat=ll[j]
 x,y=np.floor([(lon-L)/dx,(T-lat)/dy]).astype(int)
 if not (0<=x<w and 0<=y<h):return None
 assert x==int(round((lon-(L+.5*dx))/dx)) and y==int(round(((T-.5*dy)-lat)/dy))
 return x,y
def inspect(k,j):
 xy=center(k,j)
 if xy is None:return [-1,0,0,0,-1]
 x,y=xy
 L,T,dx,dy,w,h=ref[k]
 lon,lat=ll[j]
 box=small[k][ids.index(j)]
 b=int(box[1,1])
 X,Y=np.meshgrid(x+np.arange(-1,2),y+np.arange(-1,2))
 bmap=box.ravel()
 d=g.inv(np.full(9,lon),np.full(9,lat),L+(X.ravel()+.5)*dx,T-(Y.ravel()+.5)*dy)[2]
 assert d.argmin()==4 and b==bmap[4]
 z=bmap.copy();good=(z>0)&(z!=256)
 # Diagnostic for an incorrect convention treating grid edges as centers
 u,v=np.rint([(lon-L)/dx,(T-lat)/dy]).astype(int)
 e=int(box[v-y+1,u-x+1])if u<w and v<h else -1
 return [b,int(good[4]),int(good.sum()),int(e>0 and e!=256),round(float(d.min()),3)]
def edge(k,j):
 xy=center(k,j)
 if xy is None:
  L,T,dx,dy,w,h=ref[k];lon,lat=ll[j]
  assert not (L-.02<=lon<=L+w*dx+.02 and T-h*dy-.02<=lat<=T+.02)
  return [0,0,0,'']
 x,y=xy
 L,T,dx,dy,w,h=ref[k]
 n=int((w+511)//512)
 assert j==327
 z=t["edge"+str(k)]
 assert np.array_equal(z[269:272,269:272],small[k][ids.index(j)])
 i,u=np.where((z>0)&(z!=256))
 lon,lat=ll[j]
 d=g.inv(np.full(len(i),lon),np.full(len(i),lat),L+(x+u-270+.5)*dx,T-(y+i-270+.5)*dy)[2]
 return [int((d<=q).sum())for q in [10,100,1000]]+[round(float(d.min()),3) if len(d) and d.min()<=1000 else '']
names=['auv','dt','dhj','ph'];out=[]
for j in ids:
 row=dict(row=j,mode=r[j]['mode'],duration=r[j]['duration'],lon=r[j]['lon'],lat=r[j]['lat'])
 assert center(3,j)is None
 for k,key in enumerate(names[:3]):
  result=inspect(k,j)
  row[key+'_coarse']=int(r[j][key])
  row.update({key+'_'+s:v for s,v in zip(['raw','visible','near9','wrong','offset_m'],result)})
 row['all_blank']=int(not any(row[key+'_visible']for key in names[:3]))
 row['all_blank_wrong']=int(not any(row[key+'_wrong']for key in names[:3]))
 for k,key in enumerate(names):
  metrics=edge(k,j) if row['all_blank'] else ['']*4
  row.update({key+'_'+s:v for s,v in zip(['n10','n100','n1000','nearest_m'],metrics)})
 out.append(row)
with open('results.csv','w')as f:
 w=csv.DictWriter(f,list(out[0]));w.writeheader();w.writerows(out)
for key in names[:3]:
 print(key,'coarse native',collections.Counter((q[key+'_coarse'],q[key+'_visible'])for q in out))
 print('mask or outside',collections.Counter(q[key+'_raw']for q in out if not q[key+'_visible']))
 print('within one pixel of mixed edge',sum(0<q[key+'_near9']<9 for q in out))
print('all blank',sum(q['all_blank']for q in out),'edge index sensitivity',sum(q['all_blank_wrong']for q in out))
for q in out:
 if q['all_blank'] or q['all_blank_wrong']:print(q)
assert next(q['dt_nearest_m']for q in out if q['row']==327)==12.037
assert [q['row']for q in out if q['all_blank']]==[327]
assert [q['row']for q in out if q['auv_visible']!=q['auv_coarse']]==[17,378]
assert all(q['all_blank']==q['all_blank_wrong']for q in out)
