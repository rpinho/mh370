from arraydata import *
from scipy.ndimage import gaussian_filter
def avg(x):return x.mean((-1,-2),keepdims=True)
def standard(x):return np.sqrt(avg(x*x))
def norm(x):return x/np.maximum(1e-12,standard(x))
def metrics(x):
 m=(x>0)&(x!=256)
 count=m.sum((-2,-1));rate=count/(m.shape[-2]*m.shape[-1])
 assert x.ndim==3 and x.min()>=0
 idx=np.arange(len(x))[:,None,None]
 hist=np.bincount((idx*512+x)[m],minlength=len(x)*512).reshape(len(x),512)
 levels=(hist>0).sum(1);modal=hist.max(1)/np.maximum(1,count)
 y=np.where(m,x,0).astype(float)
 means=avg(y)/np.maximum(avg(m),1.e-12)
 z=np.where(m,x-means,0);scale=standard(z)
 a,b=np.meshgrid(np.linspace(-1,1,x.shape[2]),np.linspace(-1,1,x.shape[1]))
 slope=avg(z*a)/avg(a*a)*a+avg(z*b)/avg(b*b)*b
 r=np.where(m,z-slope,0)
 G=gaussian_filter(r,(0,3,3))
 sig=standard(r)
 spec=abs(np.fft.fft2(r))**2;A,B=np.meshgrid(np.fft.fftfreq(a.shape[1]),np.fft.fftfreq(a.shape[0]))
 freq=np.hypot(A,B)
 def power(mask):return spec[:,mask].sum(1)/np.maximum(spec.sum((-1,-2)),1.e-12)
 def corr(u,v):return avg(norm(u)*norm(v)).ravel()
 def same(u,v):return np.all(u==v,-1).mean(-1)
 return dict(support=rate,levels=levels,modal=modal,mean=means.ravel(),sd=scale.ravel(),detrend=sig.ravel(),texture=standard(r-G).ravel(),corrA=corr(r[:,:-1],r[:,1:]),corrB=corr(r[:,:,:-1],r[:,:,1:]),rowRepeat=same(x[:,:-1],x[:,1:]),colRepeat=same(x.transpose(0,2,1)[:,:-1],x.transpose(0,2,1)[:,1:]),lo=power((freq<.125)&(freq>0)),hi=power(freq>.25))
def tests():
 rng=np.random.default_rng(4613)
 rows=[]
 for _ in range(32):
  n=128;noise=rng.normal(0,1,(n,48,36));gradient=np.arange(36)[None,None,:]*2
  basis=[noise*0+100,100+noise*20,100+gaussian_filter(noise,(0,2,2))*100,100+noise[:,:1]*20+0*noise,70+gradient+0*noise]
  basis.append(np.take_along_axis(basis[2].reshape(n,-1),rng.random((n,48*36)).argsort(1),1).reshape(n,48,36))
  q=[metrics(np.rint(x).astype(int).clip(1,255)) for x in basis]
  assert q[0]['modal'].min()==1 and q[0]['sd'].max()==0
  assert q[1]['hi'].min()>.65 and q[2]['hi'].max()<.15
  assert q[2]['corrA'].min()>.7 and abs(q[5]['corrA']).max()<.2
  assert q[3]['rowRepeat'].min()==1 and q[4]['detrend'].max()<1e-9
  assert np.all(q[2]['levels']==q[5]['levels'])
  rows.append(np.stack([q[i]['hi']for i in [1,2,5]],1))
 a=np.concatenate(rows)
 print(len(a),'flat, noisy, correlated, repeated, trend and shuffled cases each verified. high power min median max',np.round(np.percentile(a,[0,50,100],axis=0),4))
def collect(n,x,y,angle,width):
 tr,_=transforms(x,y)
 aa=np.arange(-1620,1621,5);bb=np.arange(-920,921,5)
 A,B=np.meshgrid(aa,bb,indexing='ij')
 X,Y=tr.transform(*xy(A,B,angle));image=sample(X,Y,'blocks')
 assert (image>=0).all()
 along=np.arange(-1500,1501,10)
 rows=[]
 for cross in [-800,-400,0,400,800]:
  j0=np.searchsorted(bb,cross-width//2)
  i0=np.searchsorted(aa,along-120)
  windows=image[i0[:,None]+np.arange(48),j0:j0+width//5]
  m=metrics(windows)
  for i,r in enumerate(along):rows.append(dict(pair=n,angle=angle,width=width,along=r,cross=cross,**{k:v[i]for k,v in m.items()}))
 return rows
def run():
 dense=[];out=[]
 for n,x,y in centers():
  for angle,w in [(45,180),(43,180),(47,180),(45,120),(45,240)]:
   rows=collect(n,x,y,angle,w)
   sparse=[r for r in rows if r['along']%300==0]
   if angle==45 and w==180:dense+=rows
   out+=sparse
   mid=next(r for r in sparse if r['cross']==r['along']==0)
   comp=[r for r in sparse if r['cross']==0 and r['along'] and r['support']>=.95]
   print(n,angle,w,'target',np.round([mid[k]for k in ['support','levels','modal','mean','sd','texture','corrA','corrB','rowRepeat','hi']],4),'n ctrl',len(comp),'median',np.round([np.median([r[k]for r in comp])for k in ['mean','sd','texture','corrA','corrB','hi']],3))
 save('samples',out);save('dense',dense)
if __name__=='__main__':tests();run()
