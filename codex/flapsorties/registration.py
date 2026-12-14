from maps import *
from scipy.signal import fftconvolve
def match_correlation(A,B):
 f=A-A.mean()
 sq=nd.uniform_filter(B*B,len(A))-nd.uniform_filter(B,len(A))**2
 w=len(A)//2
 return fftconvolve(B,f[::-1,::-1],'valid')/(f.size*f.std()*np.sqrt(np.maximum(1e-8,sq[w:-w,w:-w])))
def getp(z,x,y,n,s=1.,h=0):
 v=np.linspace(-n,n,2*n+1)*s
 return nd.map_coordinates(z,[v[:,None]+y+np.zeros((1,len(v))),v[None,:]+x+np.zeros((len(v),1))],order=1)
def run():
 ref=img(78).mean(-1);ref=ref-nd.gaussian_filter(ref,5)
 rows=[];pts=[]
 for j in [75,89,94,98,84]:
  image=img(j).mean(-1);sc=G[j][2]/G[78][2]
  z=image-nd.gaussian_filter(image,5*sc)
  for y in range(185,651,26):
   for x in range(150,1080,26):
    if x>=655 and y>=480:continue
    lon,lat=xy(78,[x,y]);X,Y=ll(j,[lon,lat])
    if min(X,Y,z.shape[1]-X,z.shape[0]-Y)<22:continue
    A=getp(ref,x,y,12,1/sc)
    if A.std()<2:continue
    B=getp(z,X,Y,20)
    C=match_correlation(A,B)
    i,u=np.unravel_index(C.argmax(),C.shape)
    if C.max()<=.65 or max(abs(i-8),abs(u-8))>=8:continue
    xx,yy=X+u-8,Y+i-8
    C2=match_correlation(getp(z,xx,yy,12,sc),getp(ref,x,y,20))
    i2,u2=np.unravel_index(C2.argmax(),C2.shape)
    if C2.max()<=.65 or max(abs(i2-8),abs(u2-8))>1:continue
    geo=xy(j,[xx,yy])
    pts.append(dict(reference=j,x=x,y=y,X=xx,Y=yy,score=C.max(),reverse=C2.max(),km=earth.inv(lon,lat,*geo)[2]/1000,px=np.hypot(u-8,i-8)))
  data=[p for p in pts if p['reference']==j]
  dist=np.array([q['km']for q in data]);p=np.array([q['px']for q in data])
  rows.append(dict(reference=j,n=len(data),rms_km=np.sqrt(np.mean(dist**2)),p95_km=np.quantile(dist,.95)if len(dist)else None,p95px=np.quantile(p,.95)if len(dist)else None))
 save('bidirectional',rows);save('bidirectional_matches',pts)
if __name__=='__main__':run()
