"""Optional re-extraction of a color mask, from Figure 3 in the April report."""
from core import *
def extract(path):
 import pymupdf
 assert digest(path.read_bytes())=='491f60c42cc304790f3beb4f82653376aa9292bce5fed1e094b8ce814496bbf2'
 pdf=pymupdf.open(str(path))
 item=max(pdf[8].get_images(),key=lambda t:t[2]*t[3])
 pix=pymupdf.Pixmap(pdf,item[0])
 assert (pix.height,pix.width)==(976,1381)
 r,g,b=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3).astype(int).transpose(2,0,1)
 x,y=np.meshgrid(np.arange(1381),np.arange(976))
 area=(x>95)&(x<1360)&(y>14)&(y<905)&~((y>515)&(x>1000))
 mask=(r-g>8)&(b-g>18)&(r>175)&(b>175)&(g>160)&area
 components=nd.label(mask,np.ones((3,3)))[0]
 counts=np.bincount(components.ravel())
 return np.stack([x[mask],y[mask],counts[components[mask]]],axis=1)
if __name__=='__main__':
 import sys
 a=extract(Path(sys.argv[1]))
 p=data/'purple.npy'
 if p.exists():np.testing.assert_array_equal(np.load(p),a)
 else:np.save(p,a)
