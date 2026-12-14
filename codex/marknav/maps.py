from pathlib import Path
from PIL import Image
import numpy as np
from scipy import ndimage as ndi
import pymupdf
def getref():
 p=pymupdf.open('operator.pdf')
 assert p[11].get_images()[1][0]==69 and p.extract_image(69)['image']==Path('hes69.jpeg').read_bytes()
 # extract NOAA ETOPO1 [78,122] x [−45,−20] 1 arc min. North-up both fields.
 z=Path('eto.dods').read_bytes().split(b'Data:\n')[1]
 n=1501*2641
 assert np.array_equal(np.frombuffer(z,'>i4',2),[n,n])
 d=np.frombuffer(z,'>f4',n,offset=8).reshape(1501,2641)[::-1].astype('f4')
 lat=np.frombuffer(z,'>f8',1501,offset=n*4+16)
 lon=np.frombuffer(z,'>f8',2641,offset=n*4+24+1501*8)
 print(d.shape,lat[[0,-1]],lon[[0,-1]],np.quantile(d,[0,.5,1]))
 assert np.allclose(lat,np.linspace(-45,-20,1501)) and np.allclose(lon,np.linspace(78,122,2641))
 def get(south,east):
  p=Path(f'S{south}E{east:03}.earth_relief_01m_g.jp2')
  a=np.asarray(Image.open(p)).astype(float)
  return (a-32768)/2
 q=np.zeros(d.shape,'f4')
 for s in [30,60]:
  for e in [60,90,120]:
   i=max(s-30-20,0)*60;j=max(e-78,0)*60
   r=min(s-30-20,0)*-60;c=max(78-e,0)*60
   y=min(i+1801-r,len(q));x=min(j+1801-c,q.shape[1])
   q[i:y,j:x]=get(s,e)[r:r+(y-i),c:c+(x-j)]
 print(q.shape,np.quantile(q,[0,.5,1]),np.quantile(abs(d-q),[.1,.5,.9]))
 assert np.median(abs(d-q))<150 and np.max(abs(d-q))<4500
 np.savez_compressed('base.npz',eto=d,gmt=q)
if __name__=='__main__':getref()
