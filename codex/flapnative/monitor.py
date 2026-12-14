"""Run pending cohorts only after complete, independently parsed field pairs."""
from pack import *
import subprocess,os,time
root=Path('../validated').resolve()
def invoke(*args):
 subprocess.run([sys.executable,'-Bu',*args],check=True)
def run(n):
 names=list(urls())[:2*n]
 old=np.load('ocean.npz');u,v=old['u'],old['v'];mask=None;table=[]
 for name,url in names:
  raw=(root/name).read_bytes()
  t,data,y,x=parse(name,raw)
  if mask is None:mask=data[0]==-32768
  assert np.all((data==-32768)==mask)
  ix=np.searchsorted(old['t'],t[::3]);a=u if name[0]=='u'else v
  assert np.array_equal(old['t'][ix],t[::3]) and np.array_equal(a[ix],data[::3,::4,::4])
  table.append([name,url,len(raw),hashlib.sha256(raw).hexdigest(),t[0],t[-1],len(ix)*131*231])
 with open(f'months{n}.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('file url bytes sha256 day0 day1 exact'.split());w.writerows(table)
 os.environ['FIELD_TABLE']=f'months{n}.csv'
 invoke('native.py',str(root),str(n))
 invoke('compare.py',str(n))
 invoke('sensitivity.py',str(n))
 print('checked',n,'months',sum(x[-1]for x in table),flush=True)
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):
  names=[root/name for name,url in list(urls())[:2*n]]
  while not all(f.exists()for f in names):
   os.kill(int(os.environ['QUALIFIER']),0)
   time.sleep(20)
  run(n)
