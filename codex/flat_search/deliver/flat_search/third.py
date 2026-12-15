"""Independent native Dong Hai Jiu checks at all retained candidates using local GA archive ranges."""
from challenge import *
def extract():
 part=get(4944292468,20000000)
 raw=recover(recover(part));r=raster(2)
 off,votes=identify(r,raw)
 assert off==42939808 and votes>=8
 done=set()
 for t in [5,4]:
  for row in read(f'challenge{t}'):
   x,y=float(row['lon']),float(row['lat'])
   j,k=r.xy(x,y)
   for u in range((j-280)//512,(j+280)//512+1):
    for v in range((k-280)//512,(k+280)//512+1):
     b=u+v*r.cols
     a,n=int(r.p[324][b])-off,int(r.p[325][b])
     if not(65536<a and a+n+4<len(raw)):continue
     if b in done:continue
     done.add(b)
     assert struct.unpack_from('<I',raw,a-4)[0]==n and raw[a+n:a+n+4]==raw[a+n-4:a+n]
     block=np.frombuffer(zlib.decompress(raw[a:a+n]),dtype=r.dtype).reshape(512,512)
     path=tile(2,b)
     if path.exists():assert np.array_equal(block,np.load(path))
     else:np.save(path,block)
 print('DHJ',len(done),hashlib.sha256(part).hexdigest())
def run():
 out=[]
 for t in [5,4]:
  for j,row in enumerate(read(f'challenge{t}')):
   x,y=float(row['lon']),float(row['lat'])
   for i in [0,2]:
    z,X,Y=strip(i,x,y,250)
    R=np.hypot(X,Y[:,None])
    ok=(z>0)&(z<256)
    item=dict(level=t,rank=j+1,platform=['AUV','DT','DHJ'][i],nearest=round(R[ok].min(),1) if ok.any() else '')
    for r in [100,300,500,1000]:
     q=R<=r;item[f'decoded{r}']=round((z[q]>=0).mean(),4);item[f'positive{r}']=round(ok[q].mean(),4)
    out.append(item)
 save('secondary',out)
if __name__=='__main__':
 if '--decode' in sys.argv:extract()
 run()
