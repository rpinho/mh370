"""Audit manual figure readings against the original April 2022 publication, if provided. No network."""
from plotpoints import *
from scipy import ndimage as nd
import hashlib
def verify():
 p=next((p for p in [Path('mirror.pdf'),Path('../mirror.pdf')] if p.exists()),None)
 if p is None:raise ValueError('Place the original April 2022 mirror.pdf in analysis/ for this optional check.')
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='491f60c42cc304790f3beb4f82653376aa9292bce5fed1e094b8ce814496bbf2'
 import pymupdf
 pdf=pymupdf.open(str(p))
 def rgb(page):
  item=max(pdf[page].get_images(),key=lambda t:t[2]*t[3]);pix=pymupdf.Pixmap(pdf,item[0])
  return np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,3).astype(int).transpose(2,0,1)
 def match(mask,which,minimum):
  labels,n=nd.label(mask,np.ones((3,3)))
  expected=[(p['u'],p['v']) for p in points() if p['kind'] in which]
  counts=np.bincount(labels.ravel()); observed=[(x,y) for i,(y,x) in enumerate(nd.center_of_mass(mask,labels,np.arange(1,n+1)),1) if counts[i]>=minimum]
  for x,y in expected:
   err=min(np.hypot(x-u,y-v) for u,v in observed)
   assert err<.15,(x,y,err)
 r,g,b=rgb(6);assert r.shape==(975,1379)
 match((r>190)&(g>190)&(b<110),['possible_manmade','geological'],50)
 u,v=np.meshgrid(np.arange(1379),np.arange(975))
 ok=(u>545)&(u<562)&(v>690)&(v<705)&(g-r>10)&(g>56)&(b>56)
 assert abs(u[ok].mean()-553.09)<.05 and abs(v[ok].mean()-697.09)<.05
 r,g,b=rgb(8);assert r.shape==(976,1381)
 u,v=np.meshgrid(np.arange(1381),np.arange(976));area=(u>95)&(u<1360)&(v>14)&(v<905)&~((v>515)&(u>1000))
 match((r-g>50)&(b-g>50)&(r>125)&(b>110)&area,['new'],8)
 match((r-g>8)&(b-g>18)&(r>175)&(b>175)&(g>160)&area,['LPD'],35)
 match((g-r>18)&(g-b>20)&(g>160)&(r>130)&area,['shadow'],100)
 print('All 36 estimated map points matched the April 2022 JPEG color centroids, plus a previous-contact reference symbol.')
def reference():
 f,pos=wide();lon,lat=pos(553.09,697.09)
 d=geo.inv(lon,lat,94.802217,-33.692871)[2]
 assert d<100
 save('alignment',[dict(figure=2,pt='previous_contact',lon=round(lon,7),lat=round(lat,7),reference='GP038',distance_m=round(d,1)),dict(figure=3,pt='center',lon=round(fit(45)[1](cx0,cy0)[0],7),lat=round(fit(45)[1](cx0,cy0)[1],7),reference='published_center',distance_m=round(geo.inv(*fit(45)[1](cx0,cy0),95.3,-33.177)[2],1))])
cx0=976.9693;cy0=440.865
if __name__=='__main__':reference();verify()
