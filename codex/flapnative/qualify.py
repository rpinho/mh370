from slicecheck import *
from pathlib import Path
import os
base=Path('../raw');out=Path('../validated');out.mkdir(exist_ok=True)
cached=set()
def qualify(name):
 p=out/name
 if p.exists()and name in cached:return 'retained'
 for origin in [base,Path('../slices')]:
  f=origin/name
  if not f.exists():continue
  b=f.read_bytes()
  if valid(name,b):
   p.write_bytes(b);cached.add(name)
   print(name,len(b),origin,flush=True);return str(origin)
 return None
def test():
 raw=(base/'u201403').read_bytes()
 assert valid('u201403',raw)
 for x in (raw[:6],raw[:-1],raw[:21434233],raw[:54464857],raw[:-42],raw[:700]+b'\0'*10+raw[710:718]):
  assert not valid('u201403',x)
 assert not valid('u201404',raw)
 assert not valid('v201403',raw)
 assert not valid('v201404',next(base.glob('v201404.truncated.*')).read_bytes())
 print('truncation, date and variable rejection checks passed',flush=True)
def go():
 test()
 while True:
  missing=[name for name,url in urls()if qualify(name)is None]
  if not missing:break
  try:os.kill(31763,0);time.sleep(45)
  except ProcessLookupError:break
 for name,url in urls():
  if not qualify(name):
   if name in ('v201403','v201404'):
    try:os.kill(int(Path('../slicepid').read_text()),0)
    except (ProcessLookupError,FileNotFoundError):pass
    else:
     for k in range(30):
      if qualify(name):break
      time.sleep(30)
   if not qualify(name):
    join(name)
    assert qualify(name)
 with open('sources.csv','w')as f:
  w=csv.writer(f);w.writerow('file url bytes sha256'.split())
  for name,url in sorted(urls()):
   b=(out/name).read_bytes();w.writerow([name,url,len(b),hashlib.sha256(b).hexdigest()])
 check(out)
if __name__=='__main__':go()
