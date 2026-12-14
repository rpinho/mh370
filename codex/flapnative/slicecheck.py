from pack import *
from repair import valid
import subprocess, time, json, concurrent.futures
def chunk(name,start,stop):
 url=dict(urls())[name]
 link=url.replace('[0:1:'+str(calendar.monthrange(int(name[1:5]),int(name[-2:]))[1]-1)+']','[%s:1:%s]'%(start,stop),1)
 path=Path('../slices')/f'{name}-{start}-{stop}'
 for k in range(4):
  if not path.exists():
   proc=subprocess.run(['curl','--globoff','-fsS','--max-time','180',link,'-o',str(path)+'.part'])
   if proc.returncode:continue
   Path(str(path)+'.part').replace(path)
  b=path.read_bytes()
  try:
   h,d=b.split(b'Data:\n',1);n=stop-start+1
   assert f'Time = {n}]'.encode()in h
   assert len(d)==8*5+4*521*921*n+8*(n+521+921+1)
   ptr=0;pieces=[]
   for count,size in zip([n*521*921,n,1,521,921],[4,8,8,8,8]):
    assert (np.frombuffer(d,'>i4',2,ptr)==count).all()
    ptr+=8;pieces.append(d[ptr:ptr+count*size]);ptr+=count*size
   assert ptr==len(d)
   print(path.name,len(b),flush=True)
   return link,hashlib.sha256(b).hexdigest(),h,pieces
  except (ValueError,AssertionError):
   path.rename(path.with_suffix('.bad'+str(k)));time.sleep(3)
 raise IOError(link)
def join(name):
 days=calendar.monthrange(int(name[1:5]),int(name[-2:]))[1]
 rows=[chunk(name,i,min(i+4,days-1))for i in range(0,days,5)]
 header=rows[0][2].replace(b'Time = 5]',f'Time = {days}]'.encode())
 raw=header+b'Data:\n'
 for i in range(5):
  cont=[r[3][i]for r in rows]
  if i>=2:assert all(s==cont[0]for s in cont);cont=cont[:1]
  z=b''.join(cont);raw+=np.array([len(z)//(4 if i==0 else 8)]*2,'>i4').tobytes()+z
 assert valid(name,raw)
 d=Path('../slices')
 (d/(name+'.json')).write_text(json.dumps([r[:2]for r in rows]))
 (d/name).write_bytes(raw)
 print('assembled',name,hashlib.sha256(raw).hexdigest(),flush=True)
if __name__=='__main__':
 Path('../slices').mkdir(exist_ok=True)
 for name in sys.argv[1:]:join(name)
