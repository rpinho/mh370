import subprocess as sp, numpy as np
from scipy.ndimage import label,find_objects
def movie():
 return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-i','../raw/fieldfilm.mp4','-an','-pix_fmt','rgb24','-f','rawvideo','-']),dtype=np.uint8).reshape(30,600,900,3)
def locate(q,th=55):
 r,g,b=q.astype(int).transpose(2,0,1)
 masks={'mag':(np.minimum(r,b)-g>th),'blue':(b-np.maximum(r,g)>th),'red':(r-np.maximum(b,g)>th),'black':(np.maximum.reduce([r,b,g])<th)}
 out={}
 for k,m in masks.items():
  m[:,:350]=False;m[:45]=False;m[:,710:]=False;m[560:]=False
  a,n=label(m,np.ones((3,3)));centres=[]
  for j,(y,x) in enumerate(find_objects(a),1):
   yy,xx=np.where(a[y,x]==j)
   if len(xx)<(28 if k=='black'else 9):continue
   if k=='black' and len(xx)<.7*(y.stop-y.start)*(x.stop-x.start):continue
   centres.append([round(float(x.start+xx.mean()),2),round(float(y.start+yy.mean()),2),len(xx)])
  out[k]=centres
 return out
if __name__=='__main__':
 for i,a in enumerate(movie()[:19]):print(i,locate(a))
