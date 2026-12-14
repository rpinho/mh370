import lzma, numpy as np,csv,io,tarfile,hashlib,sys
from pathlib import Path
from pyproj import Geod
root=Path(sys.argv[1] if len(sys.argv)>1 else '..')
g=Geod(ellps='WGS84')
def rows(b):
 return list(csv.reader(io.StringIO(b.decode())))[2:]
def read(f):return list(csv.DictReader((root/f).open()))
main=read('terminalfootprint/mapped.csv')
support=read('driftwide/support.csv')
wide=rows(lzma.decompress((root/'driftwide/wide.csv.xz').read_bytes()))
X,Y=np.array([[float(r[3]),float(r[2])]for r in wide]).T
assert len(main)==313
points={}
for r,s in zip(main,support):
 k=(int(r['i']),r['mode'])
 assert k==(int(s['i']),s['mode'])
 x,y=float(r['lon']),float(r['lat'])
 sel=np.flatnonzero((abs(X-x)<.7)&(abs(Y-y)<.5))
 d=g.inv(X[sel],Y[sel],np.full(len(sel),x),np.full(len(sel),y))[2]/1000
 for rad in [25,50]:
  group=points[k,rad]={}
  for j in sel[d<=rad]:
   q=wide[j];i=q[0]
   if i not in group or q[1]<group[i][1]:group[i]=q
  assert len(group)==int(s[f'n{rad}'])
ids=set().union(*points.values())
def tracks():
 folder=root/'drift'
 expected={x.split()[1]:x.split()[0]for x in (folder/'inputs.sha256').read_text().splitlines()}
 with tarfile.open(folder/'observations.tar.xz') as tar:
  for entry in tar:
   if entry.name.startswith('tracks'):
    b=tar.extractfile(entry).read();assert hashlib.sha256(b).hexdigest()==expected[entry.name]
    yield from (q for q in rows(b) if q[0] in ids)
if __name__=='__main__':
 import subprocess
 missing=sorted(ids-{q[0] for q in tracks()})
 print('ids,missing',len(ids),len(missing),flush=True)
 for j in range(0,len(missing),60):
  names='%7C'.join(missing[j:j+60])
  url='https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,drogue_lost_date,typedeath&ID=~%22'+names+'%22'
  raw=subprocess.check_output(['curl','--http1.1','--retry','2','--connect-timeout','12','--max-time','180','--compressed','-fsSL',url])
  assert {r[0] for r in rows(raw)}==set(missing[j:j+60])
  print(j,len(raw),flush=True)
  Path(f'new{j}.csv.xz').write_bytes(lzma.compress(raw,preset=3))
