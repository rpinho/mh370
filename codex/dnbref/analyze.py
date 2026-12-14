import numpy as np,csv
from pyproj import Geod
from scipy.spatial.distance import cdist
from scipy.optimize import least_squares
from scipy.special import ndtr
g=Geod(ellps='WGS84')
rg=np.random.default_rng(370)
f=np.load('chips.npz')
kind=f['kind'];geo=f['geo'];A=f['chips'].astype(float)*1e9
day,i,j,lat,lon,km,zen,az,moon,mask,side,sq,gq,tm,q,gflag,valid,v25=f['meta'].T
zen=zen*.01
P=np.mgrid[-5:6,-5:6];rr,cc=P
maxd=np.max(np.abs(P),axis=0);ring=(maxd>2);neighbors=(maxd==1)
def background(a,ring=ring):
 b=a[:,ring];m=np.median(b,axis=1)
 noise=np.maximum(1.4826*np.median(abs(b-m[:,None]),axis=1),.00001)
 return m,noise
bg,noise=background(A)
B=A-bg[:,None,None]
c=B[:,5,5];z=c/noise
qtarget=(day==66)&(i==873)&(j==1310)
T=np.where(qtarget&(kind=='near'))[0].item()
a=A[T]
def details(A):
 bg,noise=background(A)
 B=A-bg[:,None,None]
 N=B[:,neighbors]
 u=N.argmax(axis=1);l=N.max(axis=1)
 v=np.array([int(x)for x in rr[neighbors]])[u];w=cc[neighbors][u]
 return l/noise,l/np.maximum(B[:,5,5],1e-9),v,w,(N>3*noise[:,None]).sum(axis=1)
zn,ratio,di,dj,support=details(A)
visible=(valid==121)&(sq==0)&(gq==0)
peak=(kind=='peak')&visible&~qtarget&(km<=500)
internal=(i%16>=2)&(i%16<=13)
contrast=(c>=c[T]/4)&(c<=c[T]*4)
offnight=day!=66;dark=moon>9000
sim=(z>8)&(z<20)
samecol=(kind=='channel')&~qtarget&visible
same=(kind=='same')&visible
plain=(kind=='plain')&visible
def write(name,out):
 with open(name+'.csv','w',newline='')as fh:
  w=csv.DictWriter(fh,fieldnames=list(out[0]),lineterminator='\n');w.writeheader();w.writerows(out)
def run():
 print('target',T,'kind',kind[T],'meta',f['meta'][T])
 print('central',c[T],bg[T],noise[T],z[T],zn[T],ratio[T])
 print('matching row cases total',sum(same),sum(plain),sum(peak),sum(samecol))
 for d in np.unique(day):
  x=peak&(day==d)
  print(int(d),np.median(moon[day==d])/100,sum(x),sum(x&contrast),sum(x&contrast&sim),sum(x&contrast&sim&internal),sum(x&contrast&sim&internal&(zn>=zn[T])))
 for name,x in (('peak',peak),('dark',peak&dark),('plain',plain),('channel',samecol),('same',same),('sameNightPeaks',peak&(day==66))):
  print(name,'counts',sum(x),'bg/Z/neigh/Zabove/detector',np.percentile(bg[x],[10,50,90]),np.percentile(z[x],[50,90,99,100]),np.percentile(zn[x],[50,90,99,100]),sum(x&(zn>=zn[T])),sum(x&(zn>=zn[T])&(di==1)&(dj==0)))
 print('nearest peaks')
 for k in np.where(peak&~offnight)[0][np.argsort(km[peak&~offnight])][:12]:
  print(k,np.round([lat[k],lon[k],km[k],z[k],zn[k],ratio[k],c[k],di[k],dj[k]],3))
if __name__=='__main__':run()
