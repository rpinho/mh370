import numpy as np,os,pymupdf as pm,io,struct,calendar
from pathlib import Path
from PIL import Image
from datetime import datetime,timedelta
base=Path(os.environ.get('ROOT','../..'))
G=base/'flapmemory/src/gauge'
P=base/'flapgauge/src/raw/swac.pdf'
D=base/'flapmemory/src/jan.das'
epoch=datetime(1979,1,1);jan=datetime(2014,1,1)
ref=(jan-epoch).days
idx=lambda m,d:(datetime(2014,m,d)-jan).days
windows=[(idx(1,20),idx(4,26)),(idx(8,7),idx(9,15))]
def image(k):
 doc=pm.open(P)
 im={f['xref']:f['bbox']for f in doc[33].get_image_info(xrefs=True)}
 assert im[266][0]<im[267][0] and im[268][0]<im[269][0]
 assert '21.35667°S, 55.489833°E' in doc[28].get_text()
 assert 'Démerliac' in doc[33].get_text()
 assert '20 janvier au 26 avril' in doc[48].get_text()
 data=doc.extract_image(k)['image']
 return np.asarray(Image.open(io.BytesIO(data))).astype(int)
def decode(k,m):
 path=G/f'{k}2014{m:02}'
 hdr,raw=path.read_bytes().split(b'Data:\n',1)
 n=calendar.monthrange(2014,m)[1]
 assert f'Int16 {k}[Time = {n}][st_ocean = 2][yu_ocean = 41][xu_ocean = 41]' in hdr.decode()
 i=0
 def take(nt,dtype):
  nonlocal i
  assert struct.unpack_from('>ii',raw,i)==(nt,nt)
  i+=8
  values=np.frombuffer(raw,dtype,count=nt,offset=i)
  i+=values.nbytes
  return values
 a=take(n*2*41*41,'>i4').reshape(n,2,41,41)
 t,z,y,x=[take(size,'>f8')for size in (n,2,41,41)]
 assert len(raw)==i and a.min()>=-32768 and a.max()<32768
 np.testing.assert_allclose(t,ref+idx(m,1)+np.arange(n)+.5,rtol=0,atol=1e-6)
 np.testing.assert_allclose(z,[2.5,7.5]);np.testing.assert_allclose(y,np.arange(-230,-189)/10);np.testing.assert_allclose(x,np.arange(535,576)/10)
 # Independent struct offsets for channels at area of interest
 for date in [0,n-1,n//2]:
  for row,col in [(16,20),(17,20),(16,19),(1,1)]:
   for layer in [0,1]:
    offset=8+4*(date*3362+layer*1681+row*41+col)
    assert a[date,layer,row,col]==struct.unpack_from('>i',raw,offset)[0]
    assert epoch+timedelta(days=t[date])==datetime(2014,m,date+1,12)
 return t-ref,z,y,x,np.where(a==-32768,np.nan,a*.0003051851)
def grid():
 s=D.read_text()
 for q in ['1979-01-01 00:00:00','Float32 scale_factor 3.051851E-4','Int16 missing_value -32768','Time: mean']:assert q in s
 alluv=[];time=[]
 for m in (1,2,3,4,8,9):
  t,z,y,x,u=decode('u',m)
  t2,z2,y2,x2,v=decode('v',m)
  for d,e in zip([t,z,y,x],[t2,z2,y2,x2]):np.testing.assert_array_equal(d,e)
  time.extend(t)
  alluv.append(np.stack([u,v],axis=-1))
 uv=np.concatenate(alluv)
 la=np.radians(y[:,None]);lo=np.radians(x[None,:]);la0=np.radians(-21.35667);lo0=np.radians(55.489833)
 r=2*6371.0088*np.arcsin(np.sqrt(np.sin((la-la0)/2)**2+np.cos(la)*np.cos(la0)*np.sin((lo-lo0)/2)**2))
 valid=np.isfinite(uv).all(axis=-1)
 assert np.all(valid==valid[0])
 order=np.argsort(np.where(valid[0,1],r,np.inf).ravel())
 out=[]
 for k in order[:6]:
  i,j=np.unravel_index(k,r.shape)
  out.append((y[i],x[j],r[i,j],uv[:,:,i,j,:]))
 return np.array(time),out
if __name__=='__main__':
 t,pts=grid()
 for lat,lon,r,q in pts:print(lat,lon,r,q.shape)
