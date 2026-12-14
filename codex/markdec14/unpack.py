import zlib,struct,io,glob
from pathlib import Path
import numpy as np
root=Path('../..')
def parts(raw):
    p=0
    while raw[p:p+4]==b'PK\3\4':
        method=struct.unpack_from('<H',raw,p+8)[0]
        crc,csize,usize,n,m=struct.unpack_from('<IIIHH',raw,p+14)
        k=p+30
        f=raw[k:k+n].decode()
        k+=n+m
        yield f,raw[k:k+csize],method,crc,usize
        p=k+csize
def unzip(x):
    f,b,method,crc,size=x
    if method:
        dec=zlib.decompressobj(-15)
        b=dec.decompress(b)
    return b,len(b)==size and zlib.crc32(b)==crc
def archives():
    return sorted((root/'aislater/fixed').glob('202*'))+[root/'aislater/raw/2025-02.frozen',root/'aislater/raw/2025-05.zip']
def dbfs(a):
    for x in parts(a.read_bytes()):
        if x[0].endswith('zip'):
            raw,ok=unzip(x)
            for item in parts(raw):
                if item[0].lower().endswith('.dbf'):yield item
def scan(a):
    item,=dbfs(a)
    f,b,method,crc,size=item
    z=zlib.decompressobj(-15)
    h=z.decompress(b,385)
    n,l,r=struct.unpack_from('<IHH',h,4)
    assert l==385
    fs=[h[i:i+32] for i in range(32,l-1,32)]
    fields=[x[:11].rstrip(b'\0').decode() for x in fs]
    dt=np.dtype([('flag','S1')]+[(name,'S'+str(field[16])) for name,field in zip(fields,fs)])
    assert dt.itemsize==r
    got=0
    ck=zlib.crc32(h)
    rows=[]
    while z.unconsumed_tail:
        block=z.decompress(z.unconsumed_tail,r*30000)
        ck=zlib.crc32(block,ck)
        arr=np.frombuffer(block,dtype=dt,count=len(block)//r)
        if not len(arr):break
        got+=len(arr)
        x=arr['LON'].astype(float)
        mask=(x>=90)&(x<=97.5)
        arr=arr[mask]
        y=arr['LAT'].astype(float)
        for p in arr[(y>-37)&(y<-31)]:
            assert p['flag']==b' '
            rows.append((float(p['CRAFT_ID']),float(p['LON']),float(p['LAT']),p['TIMESTAMP'].strip().decode(),float(p['COURSE']),float(p['SPEED'])))
    return a.stem,got,n,ck==crc,rows
