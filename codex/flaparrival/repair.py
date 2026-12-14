from pack import *
import subprocess,time,os
def valid(name,buf):
 try:parse(name,buf);return True
 except (ValueError,AssertionError,IndexError,OverflowError):return False
def repair(folder,name):
 url=dict(urls())[name];p=folder/name
 assert not p.name.endswith('.part')
 if p.exists() and valid(name,p.read_bytes()):return
 for i in range(3):
  alt=p.with_suffix('.repair')
  result=subprocess.run(['curl','--globoff','-fsS','--max-time','650',url,'-o',str(alt)])
  if not result.returncode and valid(name,alt.read_bytes()):
   if p.exists():
    bad=folder/(name+'.truncated.'+hashlib.sha256(p.read_bytes()).hexdigest()[:10])
    p.rename(bad)
   alt.replace(p)
   print(name,'repaired',len(p.read_bytes()),flush=True)
   return
  time.sleep(15)
 raise IOError(name)
if __name__=='__main__':
 folder=Path('../raw')
 if sys.argv[1]=='all':
  for name,url in urls():repair(folder,name)
  with open('sources.csv','w')as f:
   w=csv.writer(f);w.writerow('file url bytes sha256'.split())
   for name,url in sorted(urls()):
    b=(folder/name).read_bytes();w.writerow([name,url,len(b),hashlib.sha256(b).hexdigest()])
  check(folder)
 else:repair(folder,sys.argv[1])
