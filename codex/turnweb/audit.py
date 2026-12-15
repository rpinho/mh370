from fetch import *
from PIL import Image
from pyproj import Transformer
from collections import Counter
import numpy as np
native={int(r['row']):int(r['all_blank'])for r in csv.DictReader(open('native.csv'))}
extra={int(r['row']):int(r['blank_center'])for r in csv.DictReader(open('disks.csv'))}
assert len(native)==370 and len(extra)==50 and not set(extra).intersection(native)
native.update(extra)
assert set(native)==set(range(420))
disks={int(r['row'])for r in csv.DictReader(open('disks.csv'))if r['blank_1km']=='1'}
assert len(native)==420 and len(disks)==39 and sum(native.values())==51
tr=Transformer.from_crs(4326,3857,always_xy=True)
def alt(x,y):
 east,north=tr.transform(x,y)
 return (np.array([east,-north])/(2*np.pi*6378137)+.5)*2**23
def control():
 rng=np.random.default_rng(4607)
 x=rng.uniform(85,100,4096);y=rng.uniform(-41,-35,4096)
 p=alt(x,y).T
 q=np.array([xy(a,b) for a,b in zip(x,y)])*256
 assert np.max(abs(p-q))<1e-7 and np.array_equal(p.astype(int),q.astype(int))
 assert not np.any(np.all((p//256)==(np.roll(q,1,axis=0)//256),axis=1))
 print('4096 projection and translated controls')
def audit():
 control()
 entries={}
 for fn,status,digest,url in csv.reader(open('manifest.csv')):
  assert status in ('200','403','404')
  path=Path('tiles')/fn if status=='200'else (Path('tiles')/fn).with_suffix('.'+status)
  assert hashlib.sha256(path.read_bytes()).hexdigest()==digest and url.endswith(fn)
  entries[fn]=status
 print('requests',len(entries),Counter(entries.values()))
 rows=[]
 for i,x,y in points():
  a,b=xy(x,y);fn=name(x,y)
  assert np.max(abs(alt(x,y)-np.array([a,b])*256))<1e-7
  j,k=(int(256*z)%256 for z in [a,b])
  d=dict(row=i,lon=x,lat=y,group=('west'if i>=420 else 'disk'if i in disks else 'blank' if native[i] else 'visible'),file=fn,u=j,v=k,status=entries[fn])
  if entries[fn]=='200':
   with Image.open(Path('tiles')/fn)as im:r=np.asarray(im.convert('RGBA'))
   assert r.shape==(256,256,4)
   s=r[max(0,k-2):k+3,max(0,j-2):j+3];n=s[s[:,:,3]>0]
   d.update(alpha=int(r[k,j,3]),neighbors=len(n),pixels=s.shape[0]*s.shape[1],spread=int(np.ptp(n[:,0]))if len(n)else 0,any=int(r[:,:,3].max()))
  rows.append(d)
 with open('comparison.csv','w')as f:
  w=csv.DictWriter(f,fieldnames='row lon lat group file u v status alpha neighbors pixels spread any'.split())
  w.writeheader();w.writerows(rows)
 for tag in ['disk','blank','visible','west']:
  group=[r for r in rows if r['group']==tag]
  print(tag,len(group),'response/alpha',sorted(Counter((r['status'],r.get('alpha',-1))for r in group).items()),'nonflat',sum(r.get('spread',0)>0 for r in group),'tile with pixels',sum(r.get('any',0)>0 for r in group))
  print('different',[(r['row'],r.get('alpha'))for r in group if tag!='west'and (r.get('alpha',-1)>0)!=(tag=='visible')][:60])
if __name__=='__main__':audit()
