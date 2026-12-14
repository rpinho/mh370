import zipfile,numpy as np
from PIL import Image
z=zipfile.ZipFile('boeing.zip')
runs=[np.loadtxt(z.open(k),delimiter=',',skiprows=1) for k in z.namelist()]
X=[r[:,1:3]*[1,-1]for r in runs]
ends=np.array([[935,288],[1020,287],[782,560],[510,427],[671,716],[686,456],[795,478],[617,117],[1084,258],[531,421]],float)
m=16.8;A=np.array([534,503])
rgb=np.asarray(Image.open('chart33.jpg')).astype(float)
if __name__=='__main__':
 for i,(a,b)in enumerate(zip(X,ends)):
  w=(a-a[-1])*m+b
  r=np.linalg.norm(w-A,axis=1)
  sel=np.where(r<28)[0]
  print(i+1,b,'nearest',round(min(r),2),np.argmin(r),'interval',[(l[0],l[-1])for l in np.split(sel,np.flatnonzero(np.diff(sel)>1)+1)if len(l)],'speed drop/descent',np.argmax(runs[i][:,3]<runs[i][0,3]-100),'xy range',w.min(0).round(2),w.max(0).round(2))
