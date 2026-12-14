from pathlib import Path
from urllib.request import urlopen,Request
from concurrent.futures import ThreadPoolExecutor
import time
url='https://files.ausseabed.gov.au/survey/MH370-Phase2-SOnarImagery-Backscatter-5m-2018.zip'
def fetch(pair):
 a,b=pair;dest=Path('raw/parts')/f'{a}-{b}'
 if dest.exists() and dest.stat().st_size==b-a:return dest
 for i in range(3):
    try:
        req=Request(url,headers={'Range':f'bytes={a}-{b-1}'})
        with urlopen(req,timeout=30)as r:
            assert r.headers['Content-Range']==f'bytes {a}-{b-1}/5741836074'
            assert r.headers['ETag']=='"1cca5764c5f86917f88596b2097eddf5-1096"'
            v=r.read(b-a+1);assert len(v)==b-a
        dest.write_bytes(v);print(dest,flush=True);return dest
    except Exception as err:
        print('retry',dest,i,err,flush=True)
        time.sleep(1)
 raise ValueError(dest)
def ranges(lo,hi):
 out=[]
 for folder in ['../north/parts','../simsmall/raw/parts','../simmap/raw/parts','raw/parts']:
    for p in Path(folder).glob('*-*'):
        a,b=map(int,p.name.split('-'))
        if lo<=a<hi and b<=hi and p.stat().st_size==b-a:out.append((a,b,p))
 return sorted(out)
def gather(lo,hi):
 pairs=[];i=lo
 for a,b,p in ranges(lo,hi)+[(hi,hi,None)]:
    while i<a:
        j=min(a,i+12500000)
        pairs.append((i,j));i=j
    i=max(i,b)
 print('need MB',sum(b-a for a,b in pairs)/1e6,len(pairs),flush=True)
 with ThreadPoolExecutor(3) as ex:list(ex.map(fetch,pairs))
 i=lo
 with open('raw/gp.zip','wb')as q:
    for a,b,p in ranges(lo,hi):
      assert i>=a
      if i<b:
       q.write(p.read_bytes()[i-a:]);i=b
    assert i==hi
if __name__=='__main__':
 gather(5073699484,5741835430)
