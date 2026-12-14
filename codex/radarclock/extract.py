import numpy as np, shapefile, hashlib
from pathlib import Path
import pymupdf
def check(p,h):
 assert hashlib.sha256(Path(p).read_bytes()).hexdigest()==h
z='../../vbd_ref/source/coast.zip'
check(z,'bfa04cdbcbef07ef90dfca1dabb48062eca29900a113df0f389303e255484017')
f='../../fuelrange/fuel.pdf'
check(f,'451226f436f3e99bd72d1bc0d31b381167d39fb0888da49f9bc62a762945e69e')
pdf=pymupdf.open(f);img=pymupdf.Pixmap(pdf,95)
r,g,b=np.frombuffer(img.samples,np.uint8).reshape(697,945,3).astype(float).transpose(2,0,1)
pix=np.argwhere((r>110)&(g>110)&(r-b>25)&(g-b>25)&(abs(r-g)<40))[:,::-1]
with shapefile.Reader(z) as s:
 a=np.concatenate([np.asarray(k.points) for k in s.iterShapes(bbox=[94,2,106,11])])
 a=a[(a[:,0]>94)&(a[:,0]<106)&(a[:,1]>2)&(a[:,1]<11)]
print(len(pix),len(a))
np.savez_compressed('points.npz',pix=pix.astype('i2'),coast=a)
