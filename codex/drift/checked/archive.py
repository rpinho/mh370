"""Keep the original NOAA CSV files as a compressed checkpoint, unpack to this directory only."""
import hashlib,sys,tarfile,pathlib,io
p=pathlib.Path
files=['near.csv','march.csv','tracks0.csv','tracks80.csv','tracks160.csv']
if '--build' in sys.argv:
 with tarfile.open('observations.tar.xz','w:xz',preset=3) as t,open('inputs.sha256','w') as f:
  for name in files:
   b=p(name).read_bytes()
   m=tarfile.TarInfo(name);m.size=len(b)
   t.addfile(m,io.BytesIO(b))
   print(hashlib.sha256(b).hexdigest(),name,file=f)
else:
 expect={name:h for h,name in [s.split() for s in p('inputs.sha256').read_text().splitlines()]}
 with tarfile.open('observations.tar.xz','r:xz') as t:
  for name in files:
   b=t.extractfile(name).read()
   if hashlib.sha256(b).hexdigest()!=expect[name]:raise ValueError(name)
   if p(name).exists() and p(name).read_bytes()!=b:raise ValueError('Local data differ '+name)
   p(name).write_bytes(b)
 print('NOAA subset restored and verified')
