import csv,json,hashlib,random,datetime as dt,sys
from pathlib import Path
def key(a):
 assert len(a)==len(set(x[0]for x in a))
 for v in a:assert len(v)==6 and v[-1] in (0,1)
 return {x[0]:x[1:]for x in a}
def changes(a,b):
 x,y=key(a),key(b)
 return len(x.keys()-y.keys()),sum(x[k]!=y[k]for k in x.keys()&y.keys()),len(y.keys()-x.keys())
def tests():
 g=random.Random(117)
 for i in range(4096):
  a=[[j,g.random(),g.random(),0,0,g.randrange(2)]for j in range(8)]
  b=[x.copy()for x in a];g.shuffle(b)
  assert changes(a,b)==(0,0,0)
  b[0][g.randint(1,4)]+=1
  assert changes(a,b)==(0,1,0)
  b[1][-1]^=1;assert changes(a,b)==(0,2,0)
  assert changes(a,b[1:])==(1,1,0)
  try:key(a+[a[-1]])
  except AssertionError:continue
  raise ValueError()
 print('4096 permuted, single edits, flag edits, deletions and duplicate guards')
def digest(b):return hashlib.sha256(b).hexdigest()
def extract(root):
 meta=json.loads((root/'pinned.json').read_bytes())
 hp=(root/'track.html').read_bytes();txt=hp.decode().splitlines()
 assert all(x in txt[i-1]for i,x in [(358,'stationary positions'),(371,'var stopPoints=true'),(600,'pts.push'),(601,'(data3[a][5])'),(604,'circleMarker'),(898,'trise5631.github.io/tracking.js')])
 print('CAPTION consumer',digest(hp),'KML',digest((root/'pinned.kml').read_bytes()))
 out=[];last=None
 for i in reversed(range(7)):
  b=(root/f'{i}.js').read_bytes();d=json.loads(b[6:-1]);seq=d['data']['ARMADA 86 05'];assert seq[-1][0]==d['currTime']['ARMADA 86 05']
  t=[dt.datetime.fromisoformat(v[0])for v in seq];assert all((q-p).total_seconds()==1800 for p,q in zip(t,t[1:]))
  if last is not None:
   z=changes(last,seq);print(i,len(seq),last[-1][-1],z)
   assert z==(0,int(i==4),1) and all(x[:-1]==y[:-1] for x,y in zip(seq,last))
   if i==4:assert seq[:-2]==last[:-1] and last[-1][-1]==1 and seq[-2][-1]==0
  last=seq;out.append([meta[i]['sha'],digest(b),len(seq),*seq[-1]])
 with open('revisions.csv','w')as f:
  w=csv.writer(f);w.writerow('commit sha256 count stamp lat lon course speed flag'.split());w.writerows(out)
 Path('data.json').write_text(json.dumps(seq,separators=(',',':')))
def run():
 seq=json.load(open('data.json'));r=list(csv.DictReader(open('revisions.csv')))
 assert len(seq)==1049 and len(r)==7
 for v in r:
  k=int(v['count']);assert list(map(str,seq[k-1][:-1]))==list(v.values())[3:-1]
  assert (int(v['flag'])!=seq[k-1][-1])==(k==1044)
 print('last flags',[q['flag'] for q in r])
 for flag in [0,1]:
  q=[v for v in seq if v[-1]==flag and v[4]!='-']
  print(flag,'total',sum(v[-1]==flag for v in seq),'valid speed',len(q),'min,max',min(v[4]for v in q),max(v[4]for v in q),'under 1',sum(v[4]<1 for v in q),'over 5',sum(v[4]>5 for v in q))
tests()
if len(sys.argv)>1:extract(Path(sys.argv[1]))
run()
