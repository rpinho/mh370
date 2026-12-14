import lzma,collections
import numpy as np, csv,io,tarfile,hashlib,sys
from pathlib import Path
from pyproj import Geod
root=Path(sys.argv[1] if len(sys.argv)>1 else '..')
g=Geod(ellps='WGS84')
def sphere(x,y,u,v):
 a,b,c,d=map(np.radians,(x,y,u,v))
 return 12742.0176*np.arcsin(np.sqrt(np.sin((d-b)/2)**2+np.cos(b)*np.cos(d)*np.sin((a-c)/2)**2))
rng=np.random.default_rng(7481);n=4096
x,y=rng.uniform([88,-39],[97,-31],(n,2)).T;d=rng.uniform(.001,90,n)
u,v,_=g.fwd(x,y,rng.uniform(0,360,n),d*1000)
assert abs(g.inv(x,y,u,v)[2]/1000-d).max()<1e-8
assert abs(sphere(x,y,u,v)/d-1).max()<.006
assert not (abs(g.inv(x,y,u,v)[2]/1000-rng.permutation(d))<1e-8).sum()>8
print('4096 injections verified')
folder=root/'drift'
expected={x.split()[1]:x.split()[0]for x in (folder/'inputs.sha256').read_text().splitlines()}
with tarfile.open(folder/'observations.tar.xz') as tar:
 def get(name):
  b=tar.extractfile(name).read();assert hashlib.sha256(b).hexdigest()==expected[name]
  rows=list(csv.reader(io.StringIO(b.decode())))[2:]
  if name=='near.csv':
   other=list(csv.reader(io.StringIO(lzma.decompress(Path('wide.csv.xz').read_bytes()).decode())))[2:]
   assert all(-41<=float(r[2])<=-36 and 85<=float(r[3])<=91 for r in other)
   overlap=lambda rows:collections.Counter(tuple(r)for r in rows if -39<=float(r[2])<=-36 and 88<=float(r[3])<=91)
   c=overlap(rows);assert overlap(other)==c
   print('full, overlap',len(other),sum(c.values()))
   rows=other
  return (np.array([r[0]for r in rows]),np.array([float(r[3])for r in rows]),np.array([float(r[2])for r in rows]),np.array([bool(r[4]) and not r[4].startswith('1970') and r[4]<=r[1] for r in rows]))
 ids,X,Y,off=get('near.csv');mid,A,B,_=get('march.csv')
def read(f):return list(csv.DictReader((root/'terminalfootprint'/f).open()))
main=read('mapped.csv');bank=read('bankmap.csv')
assert len(main)==313 and len(bank)==36
groups={};res=[];same=0
for r in main+bank:
 x=float(r['lon']);y=float(r['lat'])
 sel=(abs(X-x)<.7)&(abs(Y-y)<.5);U=X[sel];V=Y[sel]
 dst=g.inv(U,V,np.full(len(U),x),np.full(len(U),y))[2]/1000
 sph=sphere(x,y,U,V)
 near=g.inv(A,B,np.full(len(A),x),np.full(len(A),y))[2]/1000
 assert np.argmin(near)==np.argmin(sphere(x,y,A,B))
 edge=min((x-85)*83,(91-x)*83,(y+41)*110,(-36-y)*110);assert edge>=50
 k=(r['i'],r['mode'],r.get('change',''));row=[*k,mid[near.argmin()],round(near.min(),4),round(edge,3)]
 for rad in [10,25,50]:
  z=set(ids[sel][dst<=rad]);q=set(ids[sel][(dst<=rad)&off[sel]])
  same+=z==set(ids[sel][sph<=rad])
  groups[k,rad]=(z,q) if edge>=rad else None
  row.extend([len(z),len(q)]if edge>=rad else ['',''])
 res.append(row)
with open('support.csv','w')as f:
 w=csv.writer(f);w.writerow('i mode change nearest km edge_lower n10 off10 n25 off25 n50 off50'.split());w.writerows(res)
print('nearest',set(r[3] for r in res),min(r[4] for r in res),max(r[4]for r in res),'sphere identical',same)
triples=[];pairs=[]
for rad in [10,25,50]:
 p=[z for (k,d),z in groups.items()if d==rad and not k[2] and z is not None]
 print(rad,len(p),np.percentile([len(z[0])for z in p],[0,50,100]),np.percentile([len(z[1])for z in p],[0,50,100]))
 for i in sorted(set(r['i']for r in main),key=int):
  a=[groups.get(((i,m,''),rad))for m in ('left','recover','right')]
  if all(a):
   sets=[]
   for j in [0,1]:
    s=[q[j] for q in a]; sets.extend([*map(len,s),len(s[0]&s[1]),len(s[1]&s[2]),len(s[0]&s[2]),len(set.intersection(*s)),len(set.union(*s))])
   triples.append([i,rad,*sets])
 tri=[[groups.get(((i,m,''),rad))for m in ('left','recover','right')]for i in set(r['i'] for r in main)]
 tri=[q for q in tri if all(q)]
 print('triples',len(tri),sum(bool(set.intersection(*(z[0]for z in q)))for q in tri))
 for i in sorted(set(r['i']for r in bank)):
  ref=groups[(i,'left','0'),rad];assert ref==groups[(i,'left',''),rad]
  for t in ['-1','-6']:
   test=groups[(i,'left',t),rad]
   if ref and test:
    a,b=ref[0],test[0];pairs.append([i,rad,t,len(a),len(b),len(a&b),len(a^b),len(ref[1]^test[1])])
with open('pairs.csv','w')as f:
 w=csv.writer(f);w.writerow('i km delta base test common diff offdiff'.split());w.writerows(pairs)
print('pairs',pairs)

with open('triples.csv','w')as f:
 w=csv.writer(f);w.writerow(['i','rad']+[pre+k for pre in ['all_','off_']for k in 'left straight right ls sr lr all3 union'.split()]);w.writerows(triples)
for rad in [10,25,50]:
 q=np.array([r[2:]for r in triples if r[1]==rad]);print('shared',rad,len(q),np.sum(q>0,axis=0),np.min(q,axis=0),np.max(q,axis=0))
assert (root/'southerndrift/pairs.csv').read_bytes()==Path('pairs.csv').read_bytes()
ret=0
for r,t in zip(csv.DictReader((root/'southerndrift/support.csv').open()),csv.DictReader(open('support.csv')),strict=True):
 for k in r:
  if r[k] and k!='edge_lower':assert r[k]==t[k]
  if k.startswith('n')and k!='nearest'and r[k]:ret+=1
print('unchanged',ret)
