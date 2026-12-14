from positive import *
from visual import geometry,inside
def search():
 t,a,s,k,q,v=testbase()
 D=dict(np.load('display.npz'))
 old,later,_,_=geometry()
 out=[]
 for ep in ('hermite','linear'):
  for tag,grp,x,y in sites():
   if grp=='S':continue
   # Site center at tail=0 and 2 km maximum inward radial translation
   d=unit(state(-30.584,ep)[0]-vec(x,y,0))
   ang=np.degrees(np.arctan2(*(-inner(d,frame(x,y))[:2])))
   for tail in [0,2000,5000,10000]:
    X,Y,_=g.fwd(x,y,ang,tail)
    b,f=exact(X,Y,q,v,ep)
    z=abs(margins(b)).max(-1)
    h=freq(f,f)
    for i,cal in enumerate(['A','B','both']):
     zz=z[:,i]if i<2 else z.max(-1)
     score=np.where(h<=0,zz,999)
     j=score.argmin()
     out.append(dict(ep=ep,tag=tag,tail=tail,cal=cal,z=zz[j],n=(score<=1).sum(),n2=(score<=2).sum(),k=k[j],t=t[j],theta=a[j],sign=s[j],freqmargin=h[j],b0=b[j,0],b1=b[j,1],f0=f[j,0],f1=f[j,1],az=ang))
     assert h[j]<0
 save('challenge',out)
 for t in [0,2000,5000,10000]:
  for cal in ['A','B','both']:
   z=[q for q in out if q['cal']==cal and q['tail']==t]
   print(t,cal,min((q['z'],q['tag'])for q in z),[sorted(set(q['tag']for q in z if q['z']<=r))for r in [1,2]])
 a=read('positive')
 for cal in ['A','B','both']:
  z=[q for q in a if q['scale']=='1'and q['ordinary']=='False' and q['cal']==cal and -39<=float(q['y0'])<=-33]
  assert len(z)==52
  x=np.array([float(q['x'])for q in z]);y=np.array([float(q['y'])for q in z])
  display=view(D,x,y).any(1);flag=inside(later,x,y)
  print('33-39',cal,len(z),'visible',sum(display),'later',flag.sum(),'outside both',sum(~display&~flag))
if __name__=='__main__':search()
