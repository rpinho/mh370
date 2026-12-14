import csv,fitz,numpy as np,pyproj
from PIL import Image
from scipy.ndimage import convolve
from io import BytesIO
tr=pyproj.Transformer.from_crs(4326,32746,always_xy=True)
target=tr.transform(92.4070625,-35.8235625)
xy=np.array([target,(503038.27,6082066.66),(399289.58,6093679.66),(589768.4,6166157.34)])/1000
grid=np.array([tr.transform(x,y) for y in [-32,-34,-36] for x in [92,94,96] if (x,y)!=(94,-34)])/1000
marks={(2,5):[(145,55),(353,55),(562,58),(149,298),(555,302),(150,540),(349,540),(548,544)],
(10,36):[(133,23),(335,23),(537,27),(135,261),(530,266),(138,499),(330,499),(524,503)],
(18,30):[(101,18),(253,18),(404,20),(103,191),(399,194),(105,364),(249,364),(394,367)]}
def fit(q,p,m):
 x=q-q.mean(0);y=p-p.mean(0)
 M=np.diag((x*y).sum(0)/(x*x).sum(0)) if m=='axes' else np.linalg.lstsq(x,y,rcond=None)[0]
 return M,p.mean(0)-q.mean(0)@M
def checks():
 r=np.random.default_rng(221)
 a=r.uniform(-10,10,(4096,2))
 x=r.uniform(-20,20,(4096,2))
 M=np.array([[1.2,.04],[.01,-.8]])
 A,t=fit(x,x@M+[25,54],'affine')
 assert abs(a@A+t-a@M-[25,54]).max()<1e-10
 p=r.permutation(len(a))
 assert np.linalg.norm((a-a[p])@A,axis=1).mean()>5
checks()
with open('contacts.csv','w') as out:
 w=csv.writer(out,lineterminator='\n')
 w.writerow('update fit tolerance label shade opposing_km'.split())
 for (n,i),px in marks.items():
  with fitz.open('raw/u%d.pdf'%n) as f:im=np.asarray(Image.open(BytesIO(f.extract_image(i)['image'])).convert('RGB')).astype(float)
  for mode in ['axes','affine']:
   M,t=fit(grid,np.array(px),mode)
   for tol in [15,30,50]:
    green=np.linalg.norm(im-[170,208,195],axis=2)<=tol
    g=green&(convolve(green.astype('i'),np.ones((3,3),int))>=5)
    for label,c in zip(['example','u2a','u2b','P11'],xy):
     if label=='P11' and n==2:continue
     pt=c@M+t
     x,y=np.rint(pt).astype(int)
     hit=g[y,x]
     dist=np.linalg.norm((np.argwhere(g!=hit)[:,::-1]-pt)@np.linalg.inv(M),axis=1).min()
     w.writerow([n,mode,tol,label,int(hit),round(dist,6)])
     if mode=='axes' and tol==30:print(n,label,int(hit),round(dist,3))
