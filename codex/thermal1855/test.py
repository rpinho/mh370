import numpy as np,xml.etree.ElementTree as E,csv,json,hashlib
from PIL import Image
from pathlib import Path
from pyproj import Geod
g=Geod(ellps='WGS84')
def image(k,day):
 im=Image.open('tiles/'+k+day+'.png')
 d={tuple(map(int,v.get('rgb').split(','))):list(map(float,v.get('value')[1:-1].split(',')))for v in E.parse('tiles/'+k+'.xml').iter('ColorMapEntry')if v.get('value')}
 a=np.array(im.convert('RGBA'))
 lut=np.full((256,2),np.nan)
 ind=np.asarray(im);ids,ix=np.unique(ind,return_index=True)
 for i,j in zip(ids,ix):
  p=a.reshape(-1,4)[j]
  if p[3]:lut[i]=d[tuple(p[:3])]
 lo,hi=lut[np.asarray(im)].transpose(2,0,1)
 return lo,hi
def grid(k):
 c,r,w=(243,75,1.125)if k=='i'else(60,18,4.5)
 s=w/512
 return -180+c*w,90-r*w,s
def loc(k,x,y):
 l,t,s=grid(k)
 return int((t-y)//s),int((x-l)//s)
def patch(k,x,y,a):
 l,t,s=grid(k);v,u=loc(k,x,y);n=18 if k=='i'else 5
 assert n<=v<512-n and n<=u<512-n
 i,j=np.mgrid[v-n:v+n+1,u-n:u+n+1]
 d=g.inv(np.full(i.shape,x),np.full(i.shape,y),l+(j+.5)*s,t-(i+.5)*s)[2]/1000
 lo,hi=a
 if k=='h':
  return [lo[v,u],hi[v,u],*[np.isfinite(lo[i,j][d<=r]).mean() for r in (1,4)]]
 b=(lo+hi)*.5
 delta=b[i,j]
 m=np.median(delta[(d>=2)&(d<=4)])
 return [lo[v,u],hi[v,u],m,b[v,u]-m,np.median(delta[d<=1])-m]
def checks():
 rng=np.random.default_rng(330)
 for k in 'ih':
  l,t,s=grid(k)
  i,j=rng.integers(0,512,(2,4096))
  a=np.zeros((512,512));a[i,j]=1
  xy=list(zip(l+(j+.5)*s,t-(i+.5)*s))
  assert all(loc(k,*p)==(u,v) for p,u,v in zip(xy,i,j))
  assert sum(a[loc(k,x,y)]for (x,_),(_,y) in zip(xy,xy[1:]+xy[:1]))<150
  for x,y in xy:
   assert loc(k,x,y)==(int((90-y)/s)%512,int((180+x)/s)%512)
for f,u,h in json.load(open('index.json')):assert hashlib.sha256((Path('tiles')/f).read_bytes()).hexdigest()==h
checks()
def at(x,y):
 return patch('i',x,y,a)+patch('h',x,y,b)
X,Y=94.12915,5.36855
rows=[]
for f in sorted(Path('tiles').glob('i*.png')):
 day=f.stem[1:];a,b=[image(k,day)for k in 'ih']
 rows.extend([[day,key,0,0,*at(x,y)]for key,x,y in [('pixel',X,Y),('fit',94.12879,5.36613)]])
 if day=='2014-03-07':
  for u,v in np.ndindex(9,9):
   if (u,v)==(4,4):continue
   x,y,_=g.fwd(X,Y,np.degrees(np.arctan2(u-4,v-4)),5000*np.hypot(u-4,v-4))
   rows.append([day,'offset',5*(u-4),5*(v-4),*at(x,y)])
with open('scores.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('date point east north low high bg point_diff disk_diff height_low height_high valid1 valid4'.split());w.writerows(rows)
for r in rows:
 if r[0]=='2014-03-07' and r[1]!='offset':print(*r)
for key in ['pixel','offset']:
 for j in [7,8]:
  a=np.array([r[j]for r in rows if r[1]==key and (key=='offset' or r[0]!='2014-03-07')]);z=next(r[j]for r in rows if r[0]=='2014-03-07' and r[1]=='pixel')
  print(key,j,len(a),np.isfinite(a).sum(),sum(a<=z),sum(a>=z),sum(abs(a)>=abs(z)))
