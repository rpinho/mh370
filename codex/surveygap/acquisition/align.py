from extract import *
import tifffile,numpy as np
from loc import *
from collections import Counter,defaultdict
def header(ix):
 a=[0,714459444,4911292468,5073699403][ix]
 raw=Path(f'raw/parts/{a}-{a+1500000}').read_bytes()
 return unpack(unpack(raw))
def unpackraw(p,twice):
 b=unpackrange(p)
 if twice:
    q=Path('raw/inner'+p.name);q.write_bytes(b)
    b=unpackrange(q);q.unlink()
 return b
def scan(t,b):
 occur=Counter(t.databytecounts)
 locate={n:a for a,n in zip(t.dataoffsets,t.databytecounts)if n>700 and occur[n]==1}
 votes=Counter()
 for m in re.finditer(b'\x78[\x01\x5e\x9c\xda]',b):
    i=m.start(); n=int.from_bytes(b[i-4:i],'little')
    if n not in locate:continue
    if b[i+n:i+n+4]!=b[i+n-4:i+n]:continue
    votes[locate[n]-i]+=1
 print(len(votes),votes.most_common(3),flush=True)
 off,v=votes.most_common(1)[0];assert v>10 and v>sum(votes.values())*.5
 return off
def extract(ix,sources):
 h=header(ix)
 tf=tifffile.TiffFile(io.BytesIO(h));t=tf.pages[0]
 with rasterio.MemoryFile(h)as g,g.open()as r:
    windows=[]
    for p in centers():
        q=register(32746)(p.mean(axis=0))
        i,j=r.index(*q)
        windows.append((i,j))
    print(ix,r.profile,r.bounds)
    required=set()
    widths=int(np.ceil(t.shape[1]/512))
    for i,j in windows:
        for row in range((i-480)//512,(i+480)//512+1):
         for col in range((j-480)//512,(j+480)//512+1):required.add(row*widths+col)
    print('need',len(required),min(t.dataoffsets[k]for k in required),max(t.dataoffsets[k]for k in required))
    good={}
    for p in sources:
        b=unpackraw(Path(p),ix!=1)
        off=scan(t,b)
        print(p,off,len(b),off+len(b))
        for k in sorted(required):
            pos=t.dataoffsets[k]-off;n=t.databytecounts[k]
            if pos<4 or pos+n+4>len(b):continue
            v=b[pos:pos+n]
            assert v[-4:]==b[pos+n:pos+n+4] and n==int.from_bytes(b[pos-4:pos],'little')
            assert len(zlib.decompress(v))==512*512*t.dtype.itemsize
            if k in good:assert good[k]==v
            good[k]=v
    print('got',len(good),'missing',len(required-set(good)),flush=True)
    if len(good)==len(required):
      with open(f'raw/tiles{ix}.tif','wb')as f:
        f.write(h)
        for k,v in good.items():f.seek(t.dataoffsets[k]-4);f.write(len(v).to_bytes(4,'little')+v+v[-4:])
      print('good')
if __name__=='__main__':
 from concurrent.futures import ThreadPoolExecutor
 entries=[['../simsmall/raw/parts/183000000-195000000'],['../simsmall/raw/parts/1700000000-1717000000'],['../north/parts/4944292468-4964292468']]
 with ThreadPoolExecutor(3)as ex:list(ex.map(extract,range(3),entries))
