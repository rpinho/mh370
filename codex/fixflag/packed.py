import zlib,json,hashlib,csv
from pathlib import Path
import sys
rows=list(csv.DictReader(open('revisions.csv')))
if len(sys.argv)>1:
 data=[(Path(sys.argv[1])/f'{i}.js').read_bytes()for i in reversed(range(7))]
 Path('versions.z').write_bytes(zlib.compress(b'\n'.join(data),9))
files=zlib.decompress(Path('versions.z').read_bytes()).split(b'\n')
assert len(files)==len(rows)==7
last=None
for i,(blob,row)in enumerate(zip(files,rows)):
 assert hashlib.sha256(blob).hexdigest()==row['sha256']
 q=json.loads(blob[6:-1])['data']['ARMADA 86 05']
 assert list(map(str,q[-1]))==list(row.values())[3:] and len(q)==1043+i
 if last:
  assert [p[:5] for p in last]==[p[:5] for p in q[:-1]]
  diffs=[(j,v[5],w[5]) for j,(v,w)in enumerate(zip(last,q))if v[5]!=w[5]]
  assert diffs==([(1043,1,0)] if i==2 else [])
  print(i,len(last),diffs)
 last=q
assert last==json.load(open('data.json'))
