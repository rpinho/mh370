from photo import *
import re
def tokens(s):
 return sorted(set(re.findall(r'(?i)GA[-_ ]?4426|M167\b|FE[-_ ]?0196\b|8377_M167|HuginES7|iy57\b',s)))
def audit():
 for k,url,r,n,dig in json.load(open('manifest.json')):
  if dig is None:print(k,r);continue
  p=Path('records')/k
  b=p.read_bytes()
  assert len(b)==n and hashlib.sha256(b).hexdigest()==dig
  if k=='proposal':continue
  print(k,r,len(b),tokens(b.decode(errors='ignore')))
  if k=='source':assert b'9fgadj8f0yxawn1kjotj1' in b
 data=json.load(open('p2.geojson'))
 rows=[r for r in data['features'] if 'M167' in str(r)]
 assert len(rows)==1 and 'FE0196' in str(rows)
 print('archival positive',tokens(str(rows)))
 for i in range(4096):
  assert tokens('A'*i+'8377_M167_004_SSL_20170112')==['8377_M167']
  assert tokens('a'*i+'FE01962 M1675 GA4430 SSL194')==[]
def result():
 pts=sites()
 for r in json.load(open('p2.geojson'))['features']:pts[r['properties']['CONTACT_RE']]=r['geometry']['coordinates'][:2]
 m=np.asarray(json.load(open('registered.json'))['etopatch'])
 loc=tran(list(pts.values()),'32746');nom=reg(m,loc)
 blue=np.linalg.norm(ph-[2,166,196],axis=2)<45
 marks=np.array([[235,333],[290,288],[372,251],[300,356]])
 for label,h in json.load(open('photo.json')).items():
  if not label.endswith('fit'):continue
  h=np.array(h)
  a=norm(ph.mean(2)).astype('f4');b=view(np.load('base.npz')[label[:3]],h,m)
  test=mask&((ix//84+iy//84)%4==2)
  y,x=np.where(test);rng=np.random.default_rng(6429);sel=rng.choice(len(y),1024,replace=False)
  x=x[sel];y=y[sel]
  v=a[y,x];v-=v.mean();v/=np.linalg.norm(v)
  true=np.corrcoef(v,b[y,x])[0,1]
  rad=rng.uniform(20,80,4096);theta=rng.uniform(0,2*np.pi,4096)
  i=y+np.rint(rad*np.sin(theta)).astype(int)[:,None]
  j=x+np.rint(rad*np.cos(theta)).astype(int)[:,None]
  w=b[i%580,j%840];w-=w.mean(1,keepdims=True)
  f=(w@v)/np.linalg.norm(w,axis=1)
  print(label,'displaced controls true,max,false',np.round((true,f.max()),4),sum(f>=true))
  assert sum(f>=true)==0
  red=reg(reverse(m),pos(np.linalg.inv(h),marks))
  # Distinct fixed locations, nearest mark and contact listed without assigning names to chart labels.
  for i,u in enumerate(red):
   d=np.linalg.norm(loc-u,axis=1)
   print('red',marks[i],np.round(tran(u,'32746',True),4),[(list(pts)[lo+np.argmin(d[lo:hi])],round(float(min(d[lo:hi])),2))for lo,hi in [(0,10),(10,14),(14,len(pts))]])
  uv=pos(h,nom)
  dist=cKDTree(np.column_stack(np.where(blue)[::-1])).query(uv)[0]
  for k,xy,d in zip(list(pts)[:14],uv[:14],dist[:14]):
   x,y=np.rint(xy).astype(int)
   print(k,x,y,ph[y,x].astype(int),round(float(d),1))
if __name__=='__main__':audit();result()
